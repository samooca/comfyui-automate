"""Backend registration for the WebChicken workflow group manager.

Group activation is intentionally handled by the accompanying frontend
extension because visual groups do not exist in ComfyUI API-format prompts.
"""

from __future__ import annotations

import json


GROUP_INPUTS = (
    "multi_reference",
    "camera_control",
    "lora_lab",
    "multi_angle",
    "inpaint_outpaint",
    "upscale",
)


class IvenWorkflowGroupController:
    """Persistent switches used by the frontend to mute/unmute node groups."""

    CATEGORY = "WebChicken/Workflow"
    DESCRIPTION = (
        "Ativa ou desativa grupos visuais do workflow. "
        "O gerenciamento ocorre no frontend e não altera os modelos."
    )
    FUNCTION = "build_state"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("group_state",)

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                name: (
                    "BOOLEAN",
                    {
                        "default": True,
                        "label_on": "ATIVO",
                        "label_off": "DESATIVADO",
                    },
                )
                for name in GROUP_INPUTS
            }
        }

    @classmethod
    def build_state(cls, **states):
        normalized = {name: bool(states.get(name, True)) for name in GROUP_INPUTS}
        return (json.dumps(normalized, ensure_ascii=False, sort_keys=True),)


NODE_CLASS_MAPPINGS = {
    "IvenWorkflowGroupController": IvenWorkflowGroupController,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    # Keep the internal class id stable so existing workflows continue to load.
    "IvenWorkflowGroupController": "WebChicken GroupManager V1",
}
