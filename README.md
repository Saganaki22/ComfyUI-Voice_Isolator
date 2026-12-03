# ComfyUI-Voice_Isolator v1.0.0

**English** | [简体中文](README_ZH.md)

Separate a recording into two playable audio tracks with [Inworld Voice Isolator](https://github.com/inworld-ai/voice-isolator). The `voice` output carries the estimated foreground speech. The `background_noise` output carries the remainder, including room noise, music, and any speech the model missed. Both retain the original sample rate, channel count, batch size, and duration.

<img width="1497" height="622" alt="Screenshot 2026-12-03 163346" src="https://github.com/user-attachments/assets/5544d584-8c7e-4c7a-ae01-192afdd0c784" />


## Audio example

Listen to the same recording before and after separation.

| Noisy input | Voice output | Background noise output |
| --- | --- | --- |
| <video controls width="320" src="https://github.com/user-attachments/assets/09c7bc71-49ff-4480-af4f-2a13f30e4955"></video><br>[MP3](https://raw.githubusercontent.com/Saganaki22/ComfyUI-Voice_Isolator/main/samples/noisy_input.mp3) | <video controls width="320" src="https://github.com/user-attachments/assets/7285131d-2a96-4b84-8776-5742eecb7bf8"></video><br>[MP3](https://raw.githubusercontent.com/Saganaki22/ComfyUI-Voice_Isolator/main/samples/voice.mp3) | <video controls width="320" src="https://github.com/user-attachments/assets/514b3512-2a5b-460e-baaa-50169493ee42"></video><br>[MP3](https://raw.githubusercontent.com/Saganaki22/ComfyUI-Voice_Isolator/main/samples/background_noise.mp3) |

## Use

Open [the example workflow](example_workflows/voice_isolator.json) and choose a recording in **Load Audio**. The example connects **Voice Isolator Model Loader** and **Load Audio** to **Voice Isolator Separate**, then saves both tracks as FLAC with separate audio players. The files appear under `output/audio/voice_isolator/`. For playback alone, connect either output to **Preview Audio**.

To try a bundled recording, use the upload button in **Load Audio** and select [speech with hiss](samples/sample_14.wav) or [speech with hum and taps](samples/sample_15.wav) from the node's `samples` folder. If this is your first run and the selected model is missing, enable **download_if_missing**. Run the workflow and listen to **Save Voice** and **Save Background Noise**.

| Loader option | Checkpoint | Use |
| --- | --- | --- |
| Offline - high quality | `denoiser.safetensors` | Best quality for recorded speech. Each frame has access to the whole processing window. |
| Realtime - medium quality | `denoiser_realtime.safetensors` | Low-latency causal model with 20 ms look-ahead. File processing speed depends on the hardware and recording. |

Enable **download_if_missing** to fetch the selected checkpoint from [Inworld on Hugging Face](https://huggingface.co/inworld/voice-isolator/tree/main). The loader checks the release SHA-256 before installing it in `ComfyUI/models/checkpoints/`. The toggle defaults to off.

For manual installation, keep the checkpoint's original filename and put it in any ComfyUI `checkpoints` directory. The loader also finds nested checkpoints, linked files and directories, and additional `checkpoints` paths registered through `extra_model_paths.yaml`. Existing files work with the download toggle off.

## Installation

### ComfyUI Manager

Open **Manager** in ComfyUI and search for `comfyui-voice-isolator`. Select **Voice Isolator** by **saganaki22**, click **Install**, then restart ComfyUI and refresh the interface. For screenshots of the current and legacy Manager interfaces, see the [ComfyUI installation guide](https://docs.comfy.org/installation/install_custom_node). Manager may install or update dependencies automatically; use the Git clone method below to leave existing dependencies untouched.

### Git clone

Run this command from the ComfyUI folder that contains `main.py`.

```shell
git clone https://github.com/saganaki22/ComfyUI-Voice_Isolator.git custom_nodes/ComfyUI-Voice_Isolator
```

From that same folder, install the pinned Inworld package with the Python interpreter that runs ComfyUI.

| ComfyUI installation | Command |
| --- | --- |
| Windows with a `venv` folder | `.\venv\Scripts\python.exe -m pip install --no-deps -r custom_nodes/ComfyUI-Voice_Isolator/requirements.txt` |
| Windows Portable | `..\python_embeded\python.exe -m pip install --no-deps -r custom_nodes/ComfyUI-Voice_Isolator/requirements.txt` |
| Already activated ComfyUI environment | `python -m pip install --no-deps -r custom_nodes/ComfyUI-Voice_Isolator/requirements.txt` |

The `--no-deps` flag prevents pip from installing, upgrading, or downgrading any dependency. If your ComfyUI environment lacks a required library, install that library separately.

Restart ComfyUI, refresh the interface, and search for **Voice Isolator Separate** to confirm installation.

## Acknowledgements

The bundled demo WAVs come unchanged from Inworld. Inworld mixed generated noise with LibriSpeech recordings (© 2014 Vassil Panayotov) licensed under CC BY 4.0. [Original mixes and source recordings](https://github.com/inworld-ai/voice-isolator/tree/c73b3fab81a870410cbac50d2f05f25edc4d10aa/demo/examples) · [Source attribution](samples/LICENSE.txt) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

- **Inworld AI** developed Voice Isolator and released the inference code and both pretrained checkpoints. [Upstream repository](https://github.com/inworld-ai/voice-isolator) · [Model weights](https://huggingface.co/inworld/voice-isolator)
- **Kijai** created the MelBandRoFormer nodes that inspired the separate model loader and two-output audio workflow. [ComfyUI-MelBandRoFormer](https://github.com/kijai/ComfyUI-MelBandRoFormer)
