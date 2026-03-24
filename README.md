# Retrieval Lab

## Pipeline

1. Load JSONL documents, queries and TSV judgments into an in-memory SQLite database. Primary keys catch duplicates, foreign keys reject orphan labels, and counts guard against an unexpected split.
2. Index 5,183 documents with SQLite FTS5. Use Unicode tokenization and Porter stemming. Quote query terms and combine unique tokens with OR. Keep stop words. Break score ties by document ID in text order.
## Sources and provenance

- Wadden et al., [Fact or Fiction? Verifying Scientific Claims](https://aclanthology.org/2020.emnlp-main.609/), 2020.
- Thakur et al., [BEIR](https://arxiv.org/abs/2104.08663), 2021.
- The initial implementation, tests and report were created with Codex. The results are measured locally on the public benchmark. No underlying paper text is distributed here.
