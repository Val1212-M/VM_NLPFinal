# NLP evaluation for skill extraction

Sources:
- NLTK `nltk.metrics.scores` (precision, recall, f_measure on sets): https://www.nltk.org/api/nltk.metrics.scores.html
- spaCy Scorer: https://spacy.io/api/scorer
- NLTK book ch. 6, evaluation: https://www.nltk.org/book/ch06.html

## Method
- Gold set: about 20 postings plus 5 résumés, hand-labelled with canonical skill ids (`tests/gold/*.json`).
- Per document: `pred = set(extract(text))`, `gold = set(labels)`.
  `nltk.metrics.scores.precision(gold, pred)`, `recall(gold, pred)`, `f_measure(gold, pred)`.
- Report micro-averaged P/R/F1 overall and the worst 10 skills (false positives are the costliest:
  they tell the user they have, or lack, the wrong thing).
- Targets for the final report: precision ≥ 0.90, recall ≥ 0.80 on the gold set.
- **Agreement:** the build logs NLTK (MWE + FreqDist) vs spaCy (EntityRuler `ent_id_`) per-posting
  skill-set agreement (docs/05 §3 step 6). Report it as an evaluation number.
- **Reference:** compare our demand ranking with the `data_jobs` `job_skills` vocabulary (docs/03).
- Compare signals: NLTK MWE-only vs spaCy EntityRuler vs combined. The report needs this table.
