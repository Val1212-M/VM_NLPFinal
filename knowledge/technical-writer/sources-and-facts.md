# Citable facts (verified 2026-12-10)

| Fact | Value | Source |
|---|---|---|
| NLTK version | 3.9.4 (also prebuilt in Pyodide) | https://pypi.org/project/nltk/ · https://pyodide.org/en/stable/usage/packages-in-pyodide.html |
| NLTK English stopwords | 198 words | `nltk.corpus.stopwords.words("english")`, https://www.nltk.org/data.html |
| `punkt_tab` size | 4.2 MB zipped / 11 MB unpacked | measured from nltk_data |
| spaCy version | 3.8.x | https://pypi.org/project/spacy/ |
| `en_core_web_sm` | 3.8.0, 12 MB, MIT, NER F 0.84 | https://spacy.io/models/en |
| Pyodide version | 314.0.8 (Python 3.14) | https://pyodide.org/en/stable/ |
| spaCy in Pyodide | not prebuilt, so build-time only | https://pyodide.org/en/stable/usage/packages-in-pyodide.html |
| Netlify build image | Ubuntu 24.04 | https://docs.netlify.com/build/configure-builds/available-software-at-build-time/ |
| Netlify Python deps | `requirements.txt` auto-installed | https://docs.netlify.com/build/configure-builds/manage-dependencies/ |
| Netlify Functions languages | JS/TS and Go (no Python) | https://docs.netlify.com/build/functions/overview/ |
| data_jobs dataset | ~786k rows, Apache-2.0, skill columns, no descriptions | https://huggingface.co/datasets/lukebarousse/data_jobs |

## Rules
- Don't round in ways that change meaning, and don't invent numbers. If a number isn't in this
  table or in `site/data/skills.json` (`n_postings`, `demand`), ask the owning agent.
- Results numbers (P/R/F1, top skills) come from qa-engineer's evaluation output and the build JSON,
  never from memory.
