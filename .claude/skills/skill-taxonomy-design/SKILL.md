---
name: skill-taxonomy-design
description: "Design and maintain the canonical skill list (data/skills_seed.jsonl, exported into site/data/skills.json): ids, labels, categories, aliases, case sensitivity, and how candidates are discovered and validated. Use when adding, merging or reviewing skills."
---

# Skill-taxonomy design (S04)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `skills-taxonomy-curator` · **Also used by:** `nltk-expert`, `spacy-expert`, `qa-engineer`

## Project rules
- `id` lowercase canonical; alias patterns share the `id`; ambiguous short skills (R, Go, C) use case-sensitive token patterns.
- Discovery signal = NLTK collocations ∩ spaCy noun chunks, then human review.
- Prefer precision: a false 'missing skill' is worse than an omitted rare skill.
- One alias list feeds both the NLTK MWETokenizer and the spaCy EntityRuler.

## Checklist before you finish
- [ ] No duplicate ids or aliases across skills
- [ ] Every skill has a category
- [ ] Validated on gold set

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/skills-taxonomy-curator/taxonomy-method.md](../../../knowledge/skills-taxonomy-curator/taxonomy-method.md)
