---
name: nltk-toolkit
description: "Use NLTK correctly in this project: RegexpTokenizer/word_tokenize, stopwords, MWETokenizer for multi-word skills, FreqDist, bigram/trigram collocations, and NLTK data handling at build time and in Pyodide. Use for any code or question involving nltk."
---

# NLTK toolkit (S02)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `nltk-expert` · **Also used by:** `skills-taxonomy-curator`, `pyodide-engineer`, `qa-engineer`

## Project rules
- NLTK runs at build time (postings) **and** in the browser via Pyodide (résumé). Keep browser-side NLTK to tokenization, stopwords and MWE matching.
- Use the shared skill-aware `RegexpTokenizer` regex (`nlp/textutils.py`), not punkt: no 4.2 MB `punkt_tab` download.
- English stopwords = 198 words; never remove skill tokens that are stopwords-like (`r`, `c`, `go`) before matching.
- Multi-word skills → `MWETokenizer` tuples from `skills.json["multiword"]`, joined with a space.
- Collocations: `BigramCollocationFinder.from_documents`, `apply_freq_filter(3)`, `likelihood_ratio`.
- Never call `nltk.download()` in the browser; ship data from our own origin.

## Checklist before you finish
- [ ] Tokenizer keeps `C++`, `C#`, `Node.js`, `.NET`, `CI/CD` intact
- [ ] MWEs built from skills.json, not hard-coded
- [ ] Data packages listed and size-checked

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/nltk-expert/README.md](../../../knowledge/nltk-expert/README.md)
- [docs/01-nltk.md](../../../docs/01-nltk.md)
