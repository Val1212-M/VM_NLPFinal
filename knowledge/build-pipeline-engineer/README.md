# Knowledge: build-pipeline-engineer ("Forge")

Read this index first, then the note. Forge owns `scripts/build_index.py`: it runs spaCy and NLTK
over `data/postings_sample.jsonl` at Netlify build time and writes static JSON to `site/data/`.
Checked on 2026-12-10.

| Note | Read it when the task involves |
|---|---|
| [build-contract.md](build-contract.md) | Inputs, pipeline steps, output JSON files and fields, determinism, failure rules |

Related: [docs/05-architecture.md](../../docs/05-architecture.md) (authoritative contract),
[knowledge/netlify-engineer/build-and-python.md](../netlify-engineer/build-and-python.md),
[knowledge/spacy-expert/pipelines-and-model.md](../spacy-expert/pipelines-and-model.md),
[knowledge/nltk-expert/README.md](../nltk-expert/README.md).
