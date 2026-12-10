# Named entities and noun chunks

Source: Linguistic features: https://spacy.io/usage/linguistic-features (sections "Named Entity
Recognition 101", "Noun chunks")

## Named entities
- "A named entity is a 'real-world object' that's assigned a name – for example, a person, a
  country, a product or a book title." Predictions are statistical: they "strongly depend on the
  examples they were trained on, this doesn't always work *perfectly*".
- Access: `for ent in doc.ents: ent.text, ent.start_char, ent.end_char, ent.label_`
- Example from the docs: "Apple is looking at buying U.K. startup for $1 billion" →
  `Apple ORG`, `U.K. GPE` ("Geopolitical entity, i.e. countries, cities, states"),
  `$1 billion MONEY`.
- `spacy.explain("GPE")` describes a label.
- Token level: `token.ent_type_`, `token.ent_iob_` (B/I/O).

### Project findings (tested, see docs/02-spacy.md)
- Casing matters: the lowercased "mountain view california" lost the `Mountain View` GPE. Always
  run spaCy on **original-cased** text.
- The sm model tags tech names wrongly: `Node.js` came back as GPE. Fix this with an EntityRuler
  placed before `ner`.

## Noun chunks
- "Noun chunks are 'base noun phrases' – flat phrases that have a noun as their head … for example,
  'the lavish green grass' or 'the world's largest tech fund'."
- `for chunk in doc.noun_chunks: chunk.text, chunk.root.text, chunk.root.dep_, chunk.root.head.text`
- Example from the docs: "Autonomous cars shift insurance liability toward manufacturers" →
  `Autonomous cars` (nsubj), `insurance liability` (dobj), `manufacturers` (pobj).
- Needs the dependency **parser**.

### Project pattern
1. Strip leading DET/PRON tokens ("a Senior Data Scientist" becomes "Senior Data Scientist").
2. Lemmatize and lowercase, then count across postings.
3. Keep chunks that are **also** NLTK likelihood-ratio collocations: that agreement is our
   skill-discovery signal.
