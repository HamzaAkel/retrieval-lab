"""Compare two BM25 field weights on the BEIR SciFact test split."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sqlite3
from urllib.request import urlopen
from zipfile import ZipFile

from report import render

URL = "https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip"
SHA256 = "536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165"
WEIGHTS = {"baseline": 1, "boosted": 3}
TOP_K = 10


def archive(path):
    if not path.exists():
        with urlopen(URL, timeout=60) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != SHA256:
            raise ValueError("Unexpected archive. Verify the source before updating the hash.")
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Archive checksum mismatch. Check the dataset path and version.")
    return ZipFile(path)


def rows(z, filename):
    with z.open("scifact/" + filename) as stream:
        for line in stream:
            yield json.loads(line)


def load(db, z):
    db.executescript("""
        CREATE TABLE docs(id TEXT PRIMARY KEY, title TEXT NOT NULL, body TEXT NOT NULL);
        CREATE TABLE questions(id TEXT PRIMARY KEY, question TEXT NOT NULL);
        CREATE TABLE labels(q TEXT REFERENCES questions, d TEXT REFERENCES docs,
                            PRIMARY KEY(q,d));
        CREATE VIRTUAL TABLE idx USING fts5(id UNINDEXED, title, body, tokenize='porter unicode61');
    """)
    with db:
        db.executemany("INSERT INTO docs VALUES(?,?,?)",
                       ((d["_id"], d["title"], d["text"]) for d in rows(z, "corpus.jsonl")))
        db.executemany("INSERT INTO questions VALUES(?,?)",
                       ((q["_id"], q["text"]) for q in rows(z, "queries.jsonl")))
        with z.open("scifact/qrels/test.tsv") as data:
            labels = csv.DictReader(io.TextIOWrapper(data, encoding="utf-8"), delimiter="\t")
            db.executemany("INSERT INTO labels VALUES(?,?)",
                           ((r["query-id"], r["corpus-id"]) for r in labels if int(r["score"]) > 0))
        db.execute("INSERT INTO idx SELECT * FROM docs")
        sizes = db.execute("""SELECT (SELECT count(*) FROM docs),
                               count(DISTINCT q), count(*) FROM labels""").fetchone()
        if sizes != (5183, 300, 339):
            raise ValueError(f"Unexpected document, query or judgment count: {sizes}")
    return sizes


def retrieve(db, question, weight):
    # Quote each token to keep FTS operators in the original text literal.
    tokens = dict.fromkeys(re.findall(r"[^\W_]+", question.lower()))
    expression = " OR ".join(f'"{term}"' for term in tokens)
    if not expression:
        return []
    found = db.execute("""
        SELECT id FROM idx WHERE idx MATCH ?
        ORDER BY bm25(idx, 0, ?, 1), id LIMIT ?
    """, (expression, weight, TOP_K))
    return [row[0] for row in found]


def score(hits, gold):
    if not gold:
        raise ValueError("A query must have a positive judgment")
    ranked = list(dict.fromkeys(hits))[:TOP_K]
    ranks = [i for i, d in enumerate(ranked, start=1) if d in gold]
    return (len(ranks) / len(gold), 1 / ranks[0] if ranks else 0,
            ranks[0] if ranks else None)


def evaluate(db):
    db.execute("""CREATE TABLE scores(
        q TEXT REFERENCES questions, variant TEXT, recall REAL, rr REAL, first_rank INTEGER,
        PRIMARY KEY(q,variant))""")
    cases = db.execute("""SELECT id, question FROM questions WHERE id IN (SELECT q FROM labels)
                          ORDER BY CAST(id AS INTEGER)""")
    records = []
    with db:
        for q, question in cases:
            gold = {r[0] for r in db.execute("SELECT d FROM labels WHERE q=?", (q,))}
            row = {"query_id": q, "relevant_count": len(gold)}
            for name, weight in WEIGHTS.items():
                hits = retrieve(db, question, weight)
                recall, rr, rank = score(hits, gold)
                db.execute("INSERT INTO scores VALUES(?,?,?,?,?)", (q, name, recall, rr, rank))
                row.update({name + "_rank": rank, name + "_recall": recall,
                            name + "_rr": rr, name + "_hits": " ".join(hits)})
            records.append(row)
    summary = {}
    for name, n, recall, mrr, misses in db.execute("""
        SELECT variant, count(*), avg(recall), avg(rr), sum(first_rank IS NULL)
        FROM scores GROUP BY variant ORDER BY variant"""):
        if n != len(records):
            raise ValueError("Incomplete evaluation")
        summary[name] = dict(queries=n, recall=recall, mrr=mrr, misses=misses)
    return summary, records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("scifact.zip"),
                        help="Official archive path. Downloads it if missing.")
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    with sqlite3.connect(":memory:") as db:
        db.execute("PRAGMA foreign_keys=ON")
        with archive(args.data) as z:
            counts = load(db, z)
        summary, records = evaluate(db)
    args.out.mkdir(exist_ok=True, parents=True)
    metadata = dict(summary=summary, weights=WEIGHTS, sqlite=sqlite3.sqlite_version,
                    sha256=SHA256, counts=counts)
    (args.out / "metrics.json").write_text(json.dumps(metadata, indent=2), encoding="utf8")
    with (args.out / "queries.csv").open("w", newline="", encoding="utf8") as file:
        writer = csv.DictWriter(file, fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)
    (args.out / "report.html").write_text(render(summary, records), encoding="utf8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
