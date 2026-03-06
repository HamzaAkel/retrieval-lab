import sqlite3
import unittest
from benchmark import score, retrieve, evaluate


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


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE VIRTUAL TABLE idx USING fts5(id UNINDEXED, title, body, tokenize='porter unicode61');
            INSERT INTO idx VALUES ('a','pond','river'),('b','river','pond');
            CREATE TABLE questions(id TEXT PRIMARY KEY, question TEXT);
            INSERT INTO questions VALUES('1','river'), ('2','ocean'), ('3','unjudged');
            CREATE TABLE labels(q TEXT, d TEXT);
            INSERT INTO labels VALUES('1','b'), ('2','a');
        """)

    def test_case_and_query_syntax(self):
        self.assertEqual(retrieve(self.db, 'RIVERS OR "??', 1), ["a", "b"])

    def test_empty_query(self):
        self.assertEqual(retrieve(self.db, "...", 1), [])

    def test_weight_changes_rank(self):
        self.assertEqual(retrieve(self.db, "river", 3), ["b", "a"])

    def test_misses_stay_in_denominator(self):
        stats, rows = evaluate(self.db)
        self.assertEqual(len(rows), 2)
        self.assertEqual(stats["baseline"]["mrr"], 0.25)
        self.assertEqual(stats["boosted"]["mrr"], 0.5)
        self.assertEqual(stats["boosted"]["misses"], 1)


if __name__ == "__main__":
    unittest.main()
