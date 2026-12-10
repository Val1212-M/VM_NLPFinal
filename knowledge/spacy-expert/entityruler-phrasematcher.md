# EntityRuler and PhraseMatcher

Sources:
- EntityRuler API: https://spacy.io/api/entityruler (source: explosion/spaCy website/docs/api/entityruler.mdx)
- Rule-based matching, "Rule-based entity recognition": https://spacy.io/usage/rule-based-matching#entityruler
- PhraseMatcher API: https://spacy.io/api/phrasematcher

## EntityRuler
- String name `entity_ruler`. "Pipeline component for rule-based named entity recognition … lets
  you add spans to the `Doc.ents` using token-based rules or exact phrase matches. It can be
  combined with the statistical `EntityRecognizer` to boost accuracy."
- Patterns: a **phrase pattern** is a string (`{"label": "ORG", "pattern": "Apple"}`); a **token
  pattern** is a list of dicts (`{"label": "GPE", "pattern": [{"LOWER": "san"}, {"LOWER": "francisco"}]}`).
- Config (`nlp.add_pipe("entity_ruler", config={...})`):
  | Setting | Meaning |
  |---|---|
  | `phrase_matcher_attr` | Attribute for the internal PhraseMatcher, e.g. `LOWER` for case-insensitive phrase patterns. Default `None` (ORTH) |
  | `validate` | Validate patterns against a JSON schema. Default `False` |
  | `overwrite_ents` | Overwrite existing entities on overlap. Default `False` |
  | `ent_id_sep` | Internal separator for ids. Default `"||"` |
  | `matcher_fuzzy_compare` (v3.5) | Fuzzy compare for the Matcher |
- **Placement** (usage guide): "If it's added **before the `"ner"` component**, the entity
  recognizer will respect the existing entity spans and adjust its predictions around it … If it's
  added **after**, the entity ruler will only add spans … if they don't overlap with existing
  entities." Use `before="ner"`.
- Overlaps: "the pattern matching most tokens takes priority. If they also happen to be equally
  long, then the match occurring first in the Doc is chosen."
- **Ids** (v2.2.2+): add `"id"` to a pattern, and the matched entity's `ent.ent_id_` is set to it.
  "allows multiple patterns to be associated with the same entity". This is our alias-to-canonical
  map, e.g. `nodejs` and `node.js` both get `id: "node.js"`.
- Methods: `add_patterns(list)`, `remove(id)` (v3.2.1), `labels`, `ent_ids`, `patterns`, `len(ruler)`.
- **Pattern files:** `ruler.to_disk("patterns.jsonl")` / `ruler.from_disk("patterns.jsonl")` read
  and write JSONL with one pattern object per line. With a directory path, they write
  `patterns.jsonl` + `cfg` instead. `nlp.to_disk()` exports the ruler's patterns automatically.
- Performance: with more than ~10,000 phrase patterns, `add_patterns` gets slow, because each
  phrase pattern is run through `nlp`. Our 150–1000 skills are fine.

## PhraseMatcher
- "lets you efficiently match large terminology lists … accepts match patterns in the form of
  `Doc` objects."
- `PhraseMatcher(vocab, attr="ORTH", validate=False)`. "Matching on the attribute `LOWER` will
  result in case-insensitive matching."
- `matcher.add(key, [nlp.make_doc(t) for t in terms], on_match=None)`. `matcher(doc)` returns
  `(match_id, start, end)` tuples, or `Span`s with `as_spans=True` (v3.0).
- Use `nlp.make_doc(text)` (tokenizer only) to build patterns quickly when matching on ORTH/LOWER.
- The EntityRuler uses a PhraseMatcher internally for string patterns.

## Project lessons (tested)
- spaCy keeps `Node.js`, `C++` and `.NET` as one token each, but splits `C#` into `C #` and
  `scikit-learn` into `scikit - learn`. **Use string (phrase) patterns for tech names**: they're
  tokenized the same way as the text. A hand-written token pattern `[{"LOWER":"node"},{"ORTH":"."},{"LOWER":"js"}]`
  never matched.
- Keep ambiguous short skills (`R`, `Go`, `C`) as case-sensitive token patterns (`{"ORTH": "R"}`).
