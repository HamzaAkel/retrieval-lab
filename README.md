# Retrieval Lab

## Pipeline

1. Load JSONL documents, queries and TSV judgments into an in-memory SQLite database. Primary keys catch duplicates, foreign keys reject orphan labels, and counts guard against an unexpected split.
2. Index 5,183 documents with SQLite FTS5. Use Unicode tokenization and Porter stemming. Quote query terms and combine unique tokens with OR. Keep stop words. Break score ties by document ID in text order.
3. Run each of the 300 judged questions twice using [FTS5 BM25](https://www.sqlite.org/fts5.html#the_bm25_function). The abstract weight stays at 1. Only the title weight changes. Lower SQLite BM25 values rank first.
4. Calculate recall as the fraction of each query’s positive judgments retrieved. Calculate reciprocal rank as 1 divided by the rank of the first hit. A miss scores zero on both metrics. SQL averages the per-query scores, giving each query equal weight.

The project evaluates the retrieval step that could feed a RAG pipeline. It does not generate answers or assess the truth of scientific claims. Relevance follows the dataset judgments, which may omit useful documents. English stemming and technical vocabulary limit generalization. In-memory indexing suits this dataset but may exhaust memory at much larger sizes.
## Sources and provenance

- Wadden et al., [Fact or Fiction? Verifying Scientific Claims](https://aclanthology.org/2020.emnlp-main.609/), 2020.
- Thakur et al., [BEIR](https://arxiv.org/abs/2104.08663), 2021.
- The initial implementation, tests and report were created with Codex. The results are measured locally on the public benchmark. No underlying paper text is distributed here.
