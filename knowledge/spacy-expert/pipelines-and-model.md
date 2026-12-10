# Pipelines and en_core_web_sm

Sources:
- Models, English: https://spacy.io/models/en
- Language processing pipelines: https://spacy.io/usage/processing-pipelines

## en_core_web_sm 3.8.0 (from spacy.io/models/en)
- "English pipeline optimized for CPU." **Size: 12 MB.** License: MIT. Author: Explosion.
- Components: tok2vec, tagger, parser, senter, attribute_ruler, lemmatizer, ner. The active
  pipeline is `tok2vec, tagger, parser, attribute_ruler, lemmatizer, ner` (`senter` is disabled
  because the parser sets sentence boundaries).
- Vectors: **0** (no word vectors; `_md` has 20k unique vectors, `_lg` 343k).
- Accuracy: TAG_ACC 0.97, DEP_UAS 0.92, DEP_LAS 0.90, **ENTS_P/R/F 0.84/0.84/0.84**.
- NER labels: CARDINAL, DATE, EVENT, FAC, GPE, LANGUAGE, LAW, LOC, MONEY, NORP, ORDINAL, ORG,
  PERCENT, PERSON, PRODUCT, QUANTITY, TIME, WORK_OF_ART.
- Trained on OntoNotes 5, ClearNLP dependency conversion, and WordNet 3.0 (for lemmas).
- Direct wheel: `https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl`.
  Pin it in `requirements.txt` as `en_core_web_sm @ <url>`.
- Alternatives: `_md` 31 MB, `_lg` 382 MB, `_trf` 436 MB (transformer; ENTS_F 0.90). All too
  heavy for no real gain here.

## Processing text (from usage/processing-pipelines)
- "When you call `nlp` on a text, spaCy will tokenize it and then call each component on the
  `Doc`, in order."
- For many texts use `nlp.pipe`: "takes an iterable of texts and yields processed Doc objects. The
  batching is done internally."
  `docs = list(nlp.pipe(texts))`, not `[nlp(t) for t in texts]`.
- `nlp.pipe(texts, n_process=2, batch_size=2000)`. The default batch size is `nlp.batch_size`
  (typically 1000). Multiprocessing has start-up overhead; for our few hundred postings, use one
  process.

## Disable vs exclude
- **Disable:** loaded but not run (`spacy.load(name, disable=[...])`, `nlp.enable_pipe` later).
- **Exclude:** not loaded at all (`spacy.load(name, exclude=["ner"])`).
- Temporary: `with nlp.select_pipes(disable=["tagger", "parser"]): ...` or
  `select_pipes(enable="parser")`.
- Project rule: **keep the parser** (noun chunks need it) and **ner** (ORG/GPE). Nothing needs to
  be disabled for the sm model.

## Adding components
- `nlp.add_pipe("entity_ruler", before="ner", config={...})`. Position matters: see
  entityruler-phrasematcher.md.
