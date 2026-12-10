# Licenses

Sources:
- Apache License 2.0: https://www.apache.org/licenses/LICENSE-2.0
- spaCy model license (MIT): https://spacy.io/models/en
- NLTK license (Apache 2.0): https://github.com/nltk/nltk/blob/develop/LICENSE.txt
- Llama 2 Community License: https://ai.meta.com/llama/license/

## Apache-2.0 §4 redistribution checklist
If we redistribute an Apache-2.0 dataset or derived files (for example a sample derived from `data_jobs`):
1. **Include a copy of the license** (`data/LICENSES/Apache-2.0.txt`).
2. **Mark modified files** with "prominent notices stating that You changed the files".
3. **Retain** copyright, patent, trademark and attribution notices from the source.
4. If the source has a **NOTICE** file, include its attribution notices.
- Apache-2.0 allows commercial use, modification and redistribution, and gives no trademark rights.

## Component licenses
| Component | License | Note |
|---|---|---|
| NLTK (code) | Apache-2.0 | NLTK data packages have their own per-corpus licenses |
| spaCy, `en_core_web_sm` | MIT | Model trained on OntoNotes 5. Only build outputs ship, not the model |
| Pyodide | MPL-2.0 | Loaded from CDN or self-hosted |
| lukebarousse/data_jobs | Apache-2.0 | Taxonomy seed |
| jacob-hugging-face/job-descriptions | llama2 tag | Secondary only; don't redistribute |

## Rule
Every posting in the committed sample has `source` and `license` fields. Hand-written or
paraphrased synthetic postings get `"source": "synthetic"` and `"license": "project"`.
