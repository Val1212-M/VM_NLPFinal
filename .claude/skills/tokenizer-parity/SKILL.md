---
name: tokenizer-parity
description: "Guarantee the build-time matcher and the in-browser (Pyodide) matcher produce identical skills for the same text. Use when touching tokenization, normalisation or matching code on either side."
---

# Tokenizer parity (S07)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `nltk-expert` · **Also used by:** `build-pipeline-engineer`, `pyodide-engineer`, `qa-engineer`

## Project rules
- Single source of truth: `nlp/textutils.py`, imported by the build and copied byte for byte to `site/py/` for Pyodide.
- Same normalisation order: Unicode NFKC → lowercase → regex tokenize → MWE merge → alias→id map.
- spaCy-only signals (NER, noun chunks) stay build-side; the browser matcher must not depend on them.
- A parity fixture (~50 sentences) runs in CI under CPython; any diff fails the build.

## Checklist before you finish
- [ ] Parity test green
- [ ] No duplicated tokenizer logic in JS

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/nltk-expert/tokenizers.md](../../../knowledge/nltk-expert/tokenizers.md)
- [knowledge/nltk-expert/mwe-tokenizer.md](../../../knowledge/nltk-expert/mwe-tokenizer.md)
- [knowledge/pyodide-engineer/filesystem-and-nltk-data.md](../../../knowledge/pyodide-engineer/filesystem-and-nltk-data.md)
