# Knowledge: spacy-expert ("Parsa")

Read this index first, then open the note for the task. These are reference notes from the
official spaCy documentation (spacy.io, and its source pages in explosion/spaCy `website/docs`).
They were checked on 2026-12-10 against spaCy 3.8.21 and `en_core_web_sm` 3.8.0. spaCy runs
**only at build time** (Netlify Python). It isn't available in Pyodide.

| Note | Read it when the task involves |
|---|---|
| [pipelines-and-model.md](pipelines-and-model.md) | Loading `en_core_web_sm`, pipeline components, `nlp.pipe`, disabling components, `add_pipe` order |
| [entities-and-noun-chunks.md](entities-and-noun-chunks.md) | NER labels (ORG, GPE, MONEY…), `doc.ents`, `doc.noun_chunks` for skill discovery |
| [entityruler-phrasematcher.md](entityruler-phrasematcher.md) | Rule-based SKILL / TOOL / JOB_TITLE entities, pattern ids, JSONL pattern files, PhraseMatcher |
| [lemmatizer.md](lemmatizer.md) | Lemmas, the English rule lemmatizer, building a lemma map for the browser |

Project context: [docs/02-spacy.md](../../docs/02-spacy.md) (tested outputs and gotchas), [docs/05-architecture.md](../../docs/05-architecture.md).
