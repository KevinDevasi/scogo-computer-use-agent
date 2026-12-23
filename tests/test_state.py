import unittest
import numpy as np
from app.state import SharedState

class StateTests(unittest.TestCase):
    def test_instruction_version_increments(self):
        state = SharedState()
        state.update_instruction("open browser")
        state.update_instruction("search docs")
        self.assertEqual(state.instruction_version, 2)
        self.assertEqual(state.latest_instruction, "search docs")

    def test_frame_update(self):
        state = SharedState()
        frame = np.zeros((10, 10, 3), dtype=np.uint8)
        state.update_frame(frame)
        self.assertEqual(state.frame_version, 1)
        self.assertIs(state.latest_frame, frame)

if __name__ == "__main__":
    unittest.main()
