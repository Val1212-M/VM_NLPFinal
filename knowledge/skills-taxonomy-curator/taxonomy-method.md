# Building the skill taxonomy

Sources:
- NLTK collocations how-to: https://www.nltk.org/howto/collocations.html
- spaCy noun chunks: https://spacy.io/usage/linguistic-features#noun-chunks
- spaCy EntityRuler ids: https://spacy.io/usage/rule-based-matching#entityruler-ent-ids
- lukebarousse/data_jobs `job_type_skills`: https://huggingface.co/datasets/lukebarousse/data_jobs

## Output contract (`data/skills_seed.jsonl`, owned by Linnea)
One EntityRuler pattern per line (docs/05 §1). Several aliases share one `id`:
```json
{"label": "SKILL", "pattern": "node.js", "id": "node.js", "category": "framework"}
{"label": "SKILL", "pattern": "nodejs", "id": "node.js", "category": "framework"}
{"label": "SKILL", "pattern": [{"ORTH": "R"}], "id": "r", "category": "programming"}
{"label": "JOB_TITLE", "pattern": "data scientist", "id": "data scientist", "category": "title"}
```
- `id` is the lowercase canonical form; string patterns are matched with `phrase_matcher_attr="LOWER"`.
- Short ambiguous skills (`R`, `Go`, `C`) use case-sensitive token patterns. The build exports them as
  `skills.json["case_sensitive"]`.
- The build derives `vocab`, `multiword`, `aliases` and `category` in `site/data/skills.json` from
  this file plus the discovered candidates.

## Method
1. **Seed** from `data_jobs` `job_skills` / `job_type_skills` (names plus category) and a hand list
   of soft skills.
2. **Discover** candidates in the sample postings:
   - NLTK: bigram/trigram finders, `apply_freq_filter(3)`, ranked by `likelihood_ratio`.
   - spaCy: `doc.noun_chunks`, lemmatized, with leading determiners stripped.
   - Keep candidates found by **both** signals; review the rest by hand.
3. **Alias** each skill (spacing, dots, plural): these become NLTK `MWETokenizer` tuples and spaCy
   EntityRuler patterns sharing `id`.
4. **Validate** against hand-labelled postings and the `data_jobs` reference vocabulary: precision/recall per skill
   (qa-engineer computes these; see the nlp-evaluation skill).
5. Keep the list **small and precise** (~150–400 skills). A wrong "missing skill" hurts the user
   more than a skipped rare one.
