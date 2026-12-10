# Job-postings datasets

Sources:
- lukebarousse/data_jobs (Hugging Face): https://huggingface.co/datasets/lukebarousse/data_jobs
- jacob-hugging-face/job-descriptions (Hugging Face): https://huggingface.co/datasets/jacob-hugging-face/job-descriptions
- Hugging Face dataset cards: https://huggingface.co/docs/hub/datasets-cards

## Chosen approach
**Primary input:** a small, curated, **cased** sample of job postings committed to the repo
(`data/postings_sample.jsonl`, 40–80 postings across 4–5 job families, under ~300 KB). The build is deterministic, needs no login,
and works offline. spaCy NER needs the original casing.

## lukebarousse/data_jobs
- License: **Apache-2.0** (on the dataset card). Downloadable without a login.
- ~786k rows, one file `data_jobs.csv`. Data/analytics roles, 2023.
- Useful columns: `job_title_short`, `job_title`, `job_location`, `job_schedule_type`,
  `company_name`, **`job_skills`** (a Python-list-like string of skills) and **`job_type_skills`**
  (skills grouped by type: programming, cloud, libraries…).
- **No job description text.** Use it to **seed and weight the skill taxonomy** (skill names, types,
  frequencies), not for NLTK/spaCy text analysis.

## jacob-hugging-face/job-descriptions
- 853 rows, `training_data.csv`. Columns: `company_name`, `job_description`, `position_title`,
  `description_length`, `model_response`.
- License tag: **llama2** (the `model_response` column is LLM output). Text is **lowercased with
  punctuation stripped**, so NER suffers and `C++` / `Node.js` are mangled.
- Use only as a secondary check for frequency stats. Don't redistribute rows without checking the
  license terms.

## Kaggle sources
- Kaggle requires login/API keys, which break the "no-login, deterministic" build. Not used.

## Sample format (project contract)
```json
{"id": "p001", "title": "Data Analyst", "company": "…", "location": "…", "text": "Original cased description …", "source": "…", "license": "…"}
```
