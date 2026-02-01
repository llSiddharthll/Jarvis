import unittest
import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scene.state import SceneState
from scene.objects import SceneObject

class TestScene(unittest.TestCase):
    def test_add_object(self):
        state = SceneState()
        self.assertEqual(len(state.objects), 0)
        
        cube = SceneObject("TestCube")
        state.add_object(cube)
        self.assertEqual(len(state.objects), 1)
        self.assertEqual(state.objects[0].name, "TestCube")

    def test_object_properties(self):
        cube = SceneObject("Cube", position=(10, 20, 30), rotation=(0, 45, 90))
        self.assertEqual(cube.position, [10, 20, 30])
        self.assertEqual(cube.rotation, [0, 45, 90])
        
        cube.move(1, 1, 1)
        self.assertEqual(cube.position, [11, 21, 31])

    def test_clear_scene(self):
        state = SceneState()
        state.add_object(SceneObject("1"))
        state.add_object(SceneObject("2"))
        self.assertEqual(len(state.objects), 2)
        
        state.clear()
        self.assertEqual(len(state.objects), 0)

if __name__ == '__main__':
    unittest.main()
