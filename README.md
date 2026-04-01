# Retrieval Lab

**Does giving paper titles more weight help a search engine?** On the BEIR SciFact test split, increasing the title weight from 1 to 3 improved mean reciprocal rank but left two more queries without a labeled hit in the first ten results.

[Download the HTML report and open it locally](results/report.html) · [Inspect all 300 rankings](results/queries.csv) · [Run metadata](results/metrics.json)

## Findings

| BM25 title weight | MRR@10 ↑ | Mean recall@10 ↑ | Queries with zero hits ↓ |
|---|---:|---:|---:|
| 1 | 0.6513 | 82.45% | 46 |
| 3 | 0.6592 | 82.06% | 48 |

The first hit moved earlier for 17 queries, later or out of range for 22, and stayed put for 261. Four queries lost every hit and two gained their first. Query 261 rose from third to first, while 768 fell from eighth to outside the top ten. The gain in reciprocal rank on 261 alone is over five times the loss on 768.

For an evidence search tool where missed evidence is expensive, keep equal weights as the baseline. For a tool focused on the first result, check the improvement on independent data before changing defaults. These are descriptive results on one test split. No significance test was performed.

## Reproduce

Use Python 3.11+ with SQLite FTS5. There are no pip dependencies, model keys or cloud services. From the project root run

```sh
python -m unittest -v
python benchmark.py
```

The first run downloads the official [BEIR SciFact archive](https://github.com/beir-cellar/beir/wiki/Datasets-available) and verifies its SHA-256. For an offline rerun, use `python benchmark.py --data path/to/scifact.zip --out rerun`. Open the resulting `report.html` in a browser. The archive is excluded from Git. Only document IDs, query IDs and calculated metrics appear in the outputs.

## Pipeline

1. Load JSONL documents, queries and TSV judgments into an in-memory SQLite database. Primary keys catch duplicates, foreign keys reject orphan labels, and counts guard against an unexpected split.
2. Index 5,183 documents with SQLite FTS5. Use Unicode tokenization and Porter stemming. Quote query terms and combine unique tokens with OR. Keep stop words. Break score ties by document ID in text order.
3. Run each of the 300 judged questions twice using [FTS5 BM25](https://www.sqlite.org/fts5.html#the_bm25_function). The abstract weight stays at 1. Only the title weight changes. Lower SQLite BM25 values rank first.
4. Calculate recall as the fraction of each query’s positive judgments retrieved. Calculate reciprocal rank as 1 divided by the rank of the first hit. A miss scores zero on both metrics. SQL averages the per-query scores, giving each query equal weight.

The project evaluates the retrieval step that could feed a RAG pipeline. It does not generate answers or assess the truth of scientific claims. Relevance follows the dataset judgments, which may omit useful documents. English stemming and technical vocabulary limit generalization. In-memory indexing suits this dataset but may exhaust memory at much larger sizes.

## Next experiment

Freeze this test report. Use the training judgments to compare weights of 1, 2 and 3. Choose a primary metric before running. For a future independent evaluation, use a separate collection or a fresh held-out split. Compare any embedding model against this baseline using the same queries and cutoff, and record latency and memory.

## Sources and provenance

- Wadden et al., [Fact or Fiction? Verifying Scientific Claims](https://aclanthology.org/2020.emnlp-main.609/), 2020.
- Thakur et al., [BEIR](https://arxiv.org/abs/2104.08663), 2021.
- The initial implementation, tests and report were created with Codex. The results are measured locally on the public benchmark. No underlying paper text is distributed here.
