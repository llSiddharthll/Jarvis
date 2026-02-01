import unittest
import math
import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.math3d import distance, normalize, dot_product

class TestMath3d(unittest.TestCase):
    def test_distance(self):
        p1 = (0, 0, 0)
        p2 = (3, 4, 0)
        self.assertEqual(distance(p1, p2), 5.0)

    def test_normalize(self):
        v = (3, 0, 0)
        self.assertEqual(normalize(v), (1, 0, 0))
        
        v_zero = (0, 0, 0)
        self.assertEqual(normalize(v_zero), (0, 0, 0))

    def test_dot_product(self):
        v1 = (1, 0, 0)
        v2 = (0, 1, 0)
        self.assertEqual(dot_product(v1, v2), 0)
        
        v3 = (1, 0, 0)
        v4 = (2, 0, 0)
        self.assertEqual(dot_product(v3, v4), 2)

if __name__ == '__main__':
    unittest.main()
