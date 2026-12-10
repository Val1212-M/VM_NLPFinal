# Build contract

The project's contract is defined in [docs/05-architecture.md](../../docs/05-architecture.md) §1–3. This note summarises it.

Sources:
- Netlify manage dependencies: https://docs.netlify.com/build/configure-builds/manage-dependencies/
- spaCy `nlp.pipe`: https://spacy.io/usage/processing-pipelines#processing
- NLTK collocations: https://www.nltk.org/howto/collocations.html
- Python `json` module: https://docs.python.org/3/library/json.html

## Pipeline (`scripts/build_index.py`)
```
data/postings_sample.jsonl  (40–80 cased postings)
data/skills_seed.jsonl      (EntityRuler patterns {label, pattern, id, category})
data/domain_stopwords.txt
  └─ scripts/build_index.py   (Python 3.12; Netlify auto-installs requirements.txt)
       1. load JSONL
       2. spaCy en_core_web_sm + entity_ruler(before="ner", phrase_matcher_attr="LOWER")
          nlp.pipe(original-cased texts) → ORG/GPE/LOC/MONEY, SKILL/TOOL ent_id_, JOB_TITLE, noun chunks
       3. NLTK on lowercased text with nlp/textutils.tokenize(): Bigram/Trigram finders
          .from_documents, freq filter, likelihood_ratio
       4. merge: candidates that are BOTH a collocation and a noun chunk → vocab (category "discovered")
       5. MWETokenizer + aliases → document-frequency FreqDist, ConditionalFreqDist by family
       6. write site/data/skills.json, stats.json, postings.json, candidates.json
       7. copy nlp/textutils.py → site/py/
       8. exit non-zero if vocab < 50 or zero postings
```

## Outputs
| File | Consumer | Key fields |
|---|---|---|
| `site/data/skills.json` | browser matcher | `generated_at, n_postings, vocab, multiword, aliases, case_sensitive, category, demand[{skill,postings,pct}], by_family, stopwords, lemma_map` |
| `site/data/stats.json` | dashboard | `top_companies, top_locations, job_titles, collocations{bigrams,trigrams}, salary_mentions` |
| `site/data/postings.json` | "best-matching postings" | `[{id,title,company,location,skills[]}]` |
| `site/data/candidates.json` | humans (curator review) | discovered n-grams with scores |

## Rules
- **Deterministic:** sort lists and keys. `generated_at` is the only field that changes between
  identical runs. `json.dump(obj, f, ensure_ascii=False, sort_keys=True, separators=(",", ":"))`.
- **Small:** total `site/data/` well under 1 MB.
- **Fail loudly:** check the required keys, that `demand` is sorted, and that `0 < pct ≤ 100`.
  Exit non-zero so Netlify doesn't deploy a broken build.
- `nlp.pipe(texts)`, not a loop of `nlp(t)`.
- **One tokenizer:** import `nlp/textutils.py` (no spaCy imports, data-free NLTK only) and copy it
  byte for byte to `site/py/`.
- No network calls during the build apart from pip. NLTK `stopwords` is downloaded to `./nltk_data`
  (`NLTK_DATA`) or vendored.
