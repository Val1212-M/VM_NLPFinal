# Lemmatizer

Sources:
- Lemmatizer API: https://spacy.io/api/lemmatizer
- Linguistic features, Lemmatization: https://spacy.io/usage/linguistic-features#lemmatization

## From the docs
- "Component for assigning base forms to tokens using rules based on part-of-speech tags, or
  lookup tables." Output goes to `Token.lemma_` (string) and `Token.lemma` (hash).
- Config: `mode` (`"lookup"`, `"rule"`, …) and `overwrite` (default False).
- **English default mode is `rule`.** The `rule` and `pos_lookup` modes "require `token.pos` from a
  previous pipeline component", which `en_core_web_sm` provides through tagger + attribute_ruler.
- Example from the docs: `nlp("I was reading the paper.")` → `['I', 'be', 'read', 'the', 'paper', '.']`;
  `nlp.get_pipe("lemmatizer").mode` → `'rule'`.
- Lemma data comes from `spacy-lookups-data`. "The provided trained pipelines already include all
  the required tables."
- A trainable alternative is `EditTreeLemmatizer` (v3.3). We don't need it.

## Project use
- Normalise noun-chunk candidates (`data pipelines` → `data pipeline`).
- Build the `lemma_map` field of `skills.json` (`{"communicating": "communicate", ...}`) at build time for soft skills.
  The browser applies it with plain Python, no spaCy needed. This replaces NLTK's
  WordNetLemmatizer, whose `wordnet` data is too big for the browser.
- Never lemmatize SKILL entities (`pandas` must stay `pandas`).
- Patterns can match on lemma: `{"LEMMA": "deploy"}` matches deploy/deployed/deploying.
