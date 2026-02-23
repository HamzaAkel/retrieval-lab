import sqlite3
import unittest
from benchmark import score, retrieve


class MetricTests(unittest.TestCase):
    def test_partial_recall(self):
        self.assertEqual(score(["x", "a"], {"a", "b"}), (0.5, 0.5, 2))


if __name__ == "__main__":
    unittest.main()
