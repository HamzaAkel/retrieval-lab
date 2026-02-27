import sqlite3
import unittest
from benchmark import score, retrieve


class MetricTests(unittest.TestCase):
    def test_partial_recall(self):
        self.assertEqual(score(["x", "a"], {"a", "b"}), (0.5, 0.5, 2))

    def test_no_hits(self):
        self.assertEqual(score([], {"a"}), (0, 0, None))

    def test_repeated_id(self):
        self.assertEqual(score(["a", "a"], {"a", "b"}), (0.5, 1, 1))

    def test_cutoff(self):
        self.assertEqual(score(list("abcdefghijk"), {"k"}), (0, 0, None))

    def test_missing_labels(self):
        with self.assertRaises(ValueError):
            score(["a"], set())


if __name__ == "__main__":
    unittest.main()
