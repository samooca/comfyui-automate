import json
import unittest

from controller.nodes import GROUP_INPUTS, IvenWorkflowGroupController


class IvenWorkflowGroupControllerTests(unittest.TestCase):
    def test_all_controls_default_to_enabled(self):
        required = IvenWorkflowGroupController.INPUT_TYPES()["required"]
        self.assertEqual(tuple(required), GROUP_INPUTS)
        self.assertTrue(all(spec[1]["default"] for spec in required.values()))

    def test_build_state_is_stable_and_boolean(self):
        result = IvenWorkflowGroupController.build_state(
            multi_reference=False,
            camera_control=1,
            lora_lab="",
        )
        state = json.loads(result[0])
        self.assertFalse(state["multi_reference"])
        self.assertTrue(state["camera_control"])
        self.assertFalse(state["lora_lab"])
        self.assertTrue(state["multi_angle"])
        self.assertTrue(state["inpaint_outpaint"])
        self.assertTrue(state["upscale"])

    def test_node_registration(self):
        from controller.nodes import NODE_CLASS_MAPPINGS

        self.assertIs(
            NODE_CLASS_MAPPINGS["IvenWorkflowGroupController"],
            IvenWorkflowGroupController,
        )


if __name__ == "__main__":
    unittest.main()
