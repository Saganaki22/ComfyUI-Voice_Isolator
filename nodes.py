import math
from pathlib import Path
from tempfile import TemporaryDirectory

import torch
import comfy.ops
from comfy import model_management as mm
from comfy import model_patcher
from comfy.utils import ProgressBar
from comfy_api.latest import io
import folder_paths
from huggingface_hub import hf_hub_download
from inworld.voice_isolation import VoiceIsolator, load_model, registry
from inworld.voice_isolation import model as model_module
from tqdm import tqdm


PRESETS = {
    "Offline - high quality": "offline",
    "Realtime - medium quality": "streaming",
}
VoiceModel = io.Custom("INWORLD_VOICE_ISOLATOR_MODEL")
CATEGORY = "audio/Voice Isolator"


class _VoiceIsolatorPatcher(model_patcher.ModelPatcher):
    # Patchers stay alive in the node output cache; ModelPatcher.__del__
    # touches module globals that may already be torn down at shutdown.
    def __del__(self):
        try:
            super().__del__()
        except Exception:
            pass


class _VoiceIsolatorPatcherDynamic(model_patcher.ModelPatcherDynamic):
    def __del__(self):
        try:
            super().__del__()
        except Exception:
            pass


def dynamic_vram_active(device):
    if device.type == "cpu":
        return False
    try:
        import comfy.memory_management

        if not comfy.memory_management.aimdo_enabled:
            return False
        import comfy_aimdo.control
        import comfy_aimdo.host_buffer
        import comfy_aimdo.model_vbar

        return (
            comfy_aimdo.control.lib is not None
            and comfy_aimdo.host_buffer.lib is not None
            and comfy_aimdo.model_vbar.lib is not None
        )
    except Exception:
        return False


def convert_modules_for_comfy(network):
    for name, module in network.named_modules():
        if name.endswith("dt_proj"):
            continue
        if type(module) is torch.nn.Linear:
            module.__class__ = comfy.ops.manual_cast.Linear
        elif type(module) is torch.nn.LayerNorm:
            module.__class__ = comfy.ops.manual_cast.LayerNorm


def estimate_units(isolator, samples, rate):
    """Rough model-pass count for one channel; only feeds progress totals."""
    n = math.ceil(samples * isolator.sample_rate / rate)
    if isolator.mode == "streaming":
        hop = isolator.model.config.hop_length
        frames = math.ceil(n / hop)
        pieces = math.ceil(frames / isolator.block_frames)
        # attention window cuts split pieces into extra blocks; the dual-lane
        # crossfade runs them twice
        window = isolator.window_frames or frames
        return pieces + 2 * (frames // window + 1) + 1
    chunk, overlap = model_module.window_samples(
        isolator.model.config.chunk_seconds,
        isolator.model.config.overlap_seconds,
        isolator.sample_rate,
        isolator.model.config.hop_length,
    )
    chunks = 1 if n <= chunk else len(range(0, n - chunk, chunk - overlap)) + 1
    return chunks * isolator.offline_passes


def hook_target(network):
    # Runs once per render window offline and once per block in a stream.
    block = network.blocks[0]
    if isinstance(block, model_module.DualPathAttention):
        return block.time_transformer.norm1
    return block.time_mamba


def checkpoint_path(mode, download_if_missing):
    entry = registry.MODELS[registry.MODE_MODELS[mode]]
    filename = entry["filename"]
    path = folder_paths.get_full_path("checkpoints", filename)
    if path:
        return path
    for relative in folder_paths.get_filename_list("checkpoints"):
        candidate = Path(relative)
        if candidate.name == filename and not candidate.parts[0].startswith(".inworld-"):
            path = folder_paths.get_full_path("checkpoints", relative)
            if path:
                return path

    destination = Path(folder_paths.models_dir) / "checkpoints" / filename
    if not download_if_missing:
        raise FileNotFoundError(
            f"Place {filename} in a configured checkpoints folder "
            f"(for example, {destination.parent}) or enable download_if_missing."
        )

    destination.parent.mkdir(parents=True, exist_ok=True)
    # Publish only a complete, verified file into the checkpoint list.
    with TemporaryDirectory(dir=destination.parent, prefix=".inworld-") as staging:
        downloaded = Path(hf_hub_download(
            repo_id=entry["repo_id"], filename=filename, revision=entry["revision"],
            local_dir=staging,
        ))
        if registry.sha256_file(str(downloaded)) != entry["sha256"]:
            raise RuntimeError(f"Checksum mismatch for {filename}. Retry the download.")
        downloaded.replace(destination)
    return str(destination)


class VoiceIsolatorLoader(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="InworldVoiceIsolatorLoader",
            display_name="Voice Isolator Model Loader",
            category=CATEGORY,
            inputs=[
                io.Combo.Input("model_name", options=list(PRESETS),
                               tooltip="Offline uses full-chunk context. Realtime uses a causal model with 20 ms look-ahead."),
                io.Boolean.Input("download_if_missing", default=False,
                                 tooltip="Download the selected Inworld checkpoint if it is missing from all configured checkpoints folders."),
            ],
            outputs=[VoiceModel.Output(display_name="model")],
        )

    @classmethod
    def execute(cls, model_name, download_if_missing):
        mode = PRESETS[model_name]
        network = load_model(checkpoint_path(mode, download_if_missing), device="cpu")
        convert_modules_for_comfy(network)
        isolator = VoiceIsolator(network, device="cpu", mode=mode, precision="fp32",
                                 lookahead_frames=2 if mode == "streaming" else 0, block_frames=50)
        load_device = mm.get_torch_device()
        patcher_class = _VoiceIsolatorPatcherDynamic if dynamic_vram_active(load_device) else _VoiceIsolatorPatcher
        patcher = patcher_class(network, load_device=load_device, offload_device=mm.unet_offload_device())
        mm.load_models_gpu([patcher], force_full_load=not patcher.is_dynamic())
        return io.NodeOutput((patcher, isolator))


class VoiceIsolatorSeparate(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="InworldVoiceIsolatorSeparate",
            display_name="Voice Isolator Separate",
            category=CATEGORY,
            inputs=[VoiceModel.Input("model"), io.Audio.Input("audio")],
            outputs=[
                io.Audio.Output(display_name="voice", tooltip="Estimated foreground speech."),
                io.Audio.Output(display_name="background_noise", tooltip="Original audio minus the isolated voice."),
            ],
        )

    @classmethod
    @torch.inference_mode()
    def execute(cls, model, audio):
        patcher, isolator = model
        mixture = audio["waveform"].detach().to(device="cpu", dtype=torch.float32)
        rate = audio["sample_rate"]
        if mixture.ndim != 3 or not mixture.numel() or rate <= 0:
            raise ValueError("Expected nonempty AUDIO shaped [batch, channels, samples] with a positive sample rate.")
        mm.load_models_gpu([patcher], force_full_load=not patcher.is_dynamic())
        device = patcher.load_device
        isolator.device = device
        isolator.precision = "bf16" if device.type == "cuda" and torch.cuda.is_bf16_supported() else "fp32"
        mode = isolator.mode

        total = mixture.shape[0] * mixture.shape[1] * estimate_units(isolator, mixture.shape[-1], rate)
        progress = ProgressBar(total)
        cli_progress = tqdm(total=total, desc=f"Voice Isolator ({mode})",
                            unit="chunk", dynamic_ncols=True, leave=True)

        def on_chunk(module, args):
            mm.throw_exception_if_processing_interrupted()
            progress.update(1)
            cli_progress.update(1)

        handle = hook_target(patcher.model).register_forward_pre_hook(on_chunk)
        try:
            voice = torch.empty_like(mixture)
            for item in range(mixture.shape[0]):
                for channel in range(mixture.shape[1]):
                    mm.throw_exception_if_processing_interrupted()
                    voice[item, channel] = isolator.isolate(mixture[item, channel], rate)
        finally:
            handle.remove()
            # Snap the total to what actually ran so the bar the console keeps
            # reads 100% on completion and the honest fraction on cancel.
            cli_progress.total = cli_progress.n
            cli_progress.close()
        return io.NodeOutput(
            {"waveform": voice, "sample_rate": rate},
            {"waveform": mixture - voice, "sample_rate": rate},
        )
