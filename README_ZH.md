# ComfyUI-Voice_Isolator v1.0.0

[English](README.md) | **简体中文**

使用 [Inworld Voice Isolator](https://github.com/inworld-ai/voice-isolator) 将录音分离为两条可播放的音轨。`voice` 输出包含估算出的前景人声，`background_noise` 输出包含其余声音，包括环境噪声、音乐以及模型未能分离的人声。两条音轨均保留原始采样率、声道数、批次大小和时长。

<img width="1497" height="622" alt="Screenshot 2026-12-03 163346" src="https://github.com/user-attachments/assets/5544d584-8c7e-4c7a-ae01-192afdd0c784" />

## 音频示例

试听同一段录音在分离前后的效果。

| 噪声输入 | 人声输出 | 背景噪声输出 |
| --- | --- | --- |
| <video controls width="320" src="https://github.com/user-attachments/assets/09c7bc71-49ff-4480-af4f-2a13f30e4955"></video><br>[MP3](https://raw.githubusercontent.com/Saganaki22/ComfyUI-Voice_Isolator/main/samples/noisy_input.mp3) | <video controls width="320" src="https://github.com/user-attachments/assets/7285131d-2a96-4b84-8776-5742eecb7bf8"></video><br>[MP3](https://raw.githubusercontent.com/Saganaki22/ComfyUI-Voice_Isolator/main/samples/voice.mp3) | <video controls width="320" src="https://github.com/user-attachments/assets/514b3512-2a5b-460e-baaa-50169493ee42"></video><br>[MP3](https://raw.githubusercontent.com/Saganaki22/ComfyUI-Voice_Isolator/main/samples/background_noise.mp3) |

## 使用方法

打开[示例工作流](example_workflows/voice_isolator.json)，在 **Load Audio** 中选择一段录音。示例将 **Voice Isolator Model Loader** 和 **Load Audio** 连接到 **Voice Isolator Separate**，然后通过独立的音频播放器将两条音轨保存为 FLAC。文件位于 `output/audio/voice_isolator/`。如果只需播放音频，将任一输出连接到 **Preview Audio** 即可。

要试用随附的录音，请点击 **Load Audio** 中的上传按钮，从节点的 `samples` 文件夹选择[带有嘶嘶声的人声](samples/sample_14.wav)或[带有嗡鸣和敲击声的人声](samples/sample_15.wav)。如果是首次运行且所选模型缺失，请启用 **download_if_missing**。运行工作流后，试听 **Save Voice** 和 **Save Background Noise**。

| 加载器选项 | 检查点 | 用途 |
| --- | --- | --- |
| Offline - high quality | `denoiser.safetensors` | 为录制的人声提供最佳质量。每一帧都可以利用整个处理窗口中的信息。 |
| Realtime - medium quality | `denoiser_realtime.safetensors` | 具有 20 毫秒前瞻的低延迟因果模型。文件处理速度取决于硬件和录音。 |

启用 **download_if_missing** 后，加载器会从 [Hugging Face 上的 Inworld](https://huggingface.co/inworld/voice-isolator/tree/main) 下载所选检查点，并在安装到 `ComfyUI/models/checkpoints/` 前校验发布版本的 SHA-256。此开关默认关闭。

手动安装时，请保留检查点的原始文件名，并将其放入任意 ComfyUI `checkpoints` 目录。加载器也能找到嵌套的检查点、链接的文件和目录，以及通过 `extra_model_paths.yaml` 注册的其他 `checkpoints` 路径。已有文件在关闭下载开关时也可使用。

## 安装

### ComfyUI Manager

打开 ComfyUI 中的 **Manager**，搜索 `comfyui-voice-isolator`。选择 **saganaki22** 开发的 **Voice Isolator**，点击 **Install**，然后重启 ComfyUI 并刷新界面。有关当前和旧版 Manager 界面的截图，请参阅 [ComfyUI 安装指南](https://docs.comfy.org/installation/install_custom_node)。Manager 可能会自动安装或更新依赖；如需保持现有依赖不变，请使用下方的 Git 克隆方式。

### Git 克隆

在包含 `main.py` 的 ComfyUI 文件夹中运行以下命令。

```shell
git clone https://github.com/saganaki22/ComfyUI-Voice_Isolator.git custom_nodes/ComfyUI-Voice_Isolator
```

在同一文件夹中，使用运行 ComfyUI 的 Python 解释器安装指定版本的 Inworld 软件包。

| ComfyUI 安装方式 | 命令 |
| --- | --- |
| 带有 `venv` 文件夹的 Windows 安装 | `.\venv\Scripts\python.exe -m pip install --no-deps -r custom_nodes/ComfyUI-Voice_Isolator/requirements.txt` |
| Windows 便携版 | `..\python_embeded\python.exe -m pip install --no-deps -r custom_nodes/ComfyUI-Voice_Isolator/requirements.txt` |
| 已激活的 ComfyUI 环境 | `python -m pip install --no-deps -r custom_nodes/ComfyUI-Voice_Isolator/requirements.txt` |

`--no-deps` 参数可阻止 pip 安装、升级或降级任何依赖。如果 ComfyUI 环境缺少所需的库，请单独安装该库。

重启 ComfyUI，刷新界面，然后搜索 **Voice Isolator Separate**，确认安装成功。

## 致谢

随附的演示 WAV 文件原封不动地来自 Inworld。Inworld 将生成的噪声与采用 CC BY 4.0 许可证的 LibriSpeech 录音（© 2014 Vassil Panayotov）混合。[原始混合音频和源录音](https://github.com/inworld-ai/voice-isolator/tree/c73b3fab81a870410cbac50d2f05f25edc4d10aa/demo/examples) · [来源说明](samples/LICENSE.txt) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

- **Inworld AI** 开发了 Voice Isolator，并发布了推理代码和两个预训练检查点。[上游仓库](https://github.com/inworld-ai/voice-isolator) · [模型权重](https://huggingface.co/inworld/voice-isolator)
- **Kijai** 创建了 MelBandRoFormer 节点，为独立模型加载器和双输出音频工作流提供了灵感。[ComfyUI-MelBandRoFormer](https://github.com/kijai/ComfyUI-MelBandRoFormer)
