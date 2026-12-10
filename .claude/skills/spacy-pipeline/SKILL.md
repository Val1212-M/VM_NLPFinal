---
name: spacy-pipeline
description: "Use spaCy 3.8 with en_core_web_sm at build time: nlp.pipe, EntityRuler (before ner) with SKILL ids, PhraseMatcher, NER labels, noun chunks and the rule lemmatizer. Use for any code or question involving spacy."
---

# spaCy pipeline (S03)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `spacy-expert` · **Also used by:** `skills-taxonomy-curator`, `build-pipeline-engineer`

## Project rules
- spaCy is **build-time only** (not available in Pyodide). Its outputs ship as JSON.
- Run on original-cased text; lowercasing destroys NER.
- `nlp.add_pipe("entity_ruler", before="ner", config={"phrase_matcher_attr": "LOWER"})`; patterns carry `id` = canonical skill id.
- Use phrase (string) patterns for tech names; token patterns only for case-sensitive short skills (`{"ORTH": "R"}`).
- Process with `nlp.pipe(texts)`; keep parser (noun chunks) and ner.
- Never lemmatize SKILL entities.

## Checklist before you finish
- [ ] `en_core_web_sm` pinned via wheel URL
- [ ] EntityRuler before ner
- [ ] `ent.ent_id_` used for canonical ids
- [ ] Noun chunks stripped of determiners

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/spacy-expert/README.md](../../../knowledge/spacy-expert/README.md)
- [docs/02-spacy.md](../../../docs/02-spacy.md)
