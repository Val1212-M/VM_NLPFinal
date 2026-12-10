---
name: corpus-curation-licensing
description: "Curate the committed job-postings sample and track the licence and source of every record; apply Apache-2.0 redistribution duties. Use when adding data to data/ or reviewing dataset licences."
---

# Corpus curation & licensing (S05)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `skills-taxonomy-curator` · **Also used by:** `privacy-reviewer`, `technical-writer`

## Project rules
- Primary data = curated, cased sample in `data/postings_sample.jsonl`; no login-gated sources (Kaggle) in the build.
- Every record has `source` and `license`. `jacob-hugging-face/job-descriptions` (llama2 tag, lowercased) is secondary and not redistributed.
- Apache-2.0 (data_jobs): include licence copy, mark modified files, retain notices, include NOTICE if present.
- No personal data of real candidates in the repo.

## Checklist before you finish
- [ ] Licence file present for each redistributed source
- [ ] Sample is cased and de-duplicated
- [ ] README credits sources

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/skills-taxonomy-curator/datasets.md](../../../knowledge/skills-taxonomy-curator/datasets.md)
- [knowledge/skills-taxonomy-curator/licenses.md](../../../knowledge/skills-taxonomy-curator/licenses.md)
- [docs/03-dataset.md](../../../docs/03-dataset.md)
