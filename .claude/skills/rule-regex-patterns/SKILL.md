---
name: rule-regex-patterns
description: "Write and test regular expressions and rule patterns (NLTK RegexpTokenizer, spaCy EntityRuler/Matcher patterns) that handle tech tokens like C++, C#, .NET, Node.js and CI/CD. Use when writing any regex or match pattern."
---

# Rule & regex patterns (S06)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `spacy-expert` · **Also used by:** `nltk-expert`, `skills-taxonomy-curator`

## Project rules
- Shared tokenizer regex (verified): `\.?[a-z0-9][a-z0-9+#]*(?:[./\-][a-z0-9+#]+)*` on lowercased text.
- spaCy keeps `Node.js`, `C++`, `.NET` as one token but splits `C#` and `scikit-learn`: use phrase patterns.
- Anchor short skills with word boundaries / exact ORTH to avoid matching 'R' in every word.
- Every pattern ships with positive and negative test cases.

## Checklist before you finish
- [ ] Parametrized pytest for each tricky token
- [ ] No catastrophic backtracking (no nested unbounded quantifiers)

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/nltk-expert/tokenizers.md](../../../knowledge/nltk-expert/tokenizers.md)
- [knowledge/spacy-expert/entityruler-phrasematcher.md](../../../knowledge/spacy-expert/entityruler-phrasematcher.md)
