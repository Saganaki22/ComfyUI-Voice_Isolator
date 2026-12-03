from comfy_api.latest import ComfyExtension

from .nodes import VoiceIsolatorLoader, VoiceIsolatorSeparate


class VoiceIsolatorExtension(ComfyExtension):
    async def get_node_list(self):
        return [VoiceIsolatorLoader, VoiceIsolatorSeparate]


async def comfy_entrypoint():
    return VoiceIsolatorExtension()
