# MWETokenizer: multi-word skills as single tokens

Source: https://www.nltk.org/api/nltk.tokenize.mwe.html

## From the docs
- "A `MWETokenizer` takes a string which has already been divided into tokens and retokenizes it,
  merging multi-word expressions into single tokens, using a lexicon of MWEs."
- `MWETokenizer(mwes=None, separator='_')`. `mwes` is a list of word sequences.
- `tokenizer.add_mwe(('in', 'spite', 'of'))` adds one expression. The lexicon is stored as a word
  trie (`util.Trie`, a dict of dicts with `True` marking a valid end).
- Example from the docs:
  ```python
  >>> tokenizer = MWETokenizer([('a', 'little'), ('a', 'little', 'bit'), ('a', 'lot')])
  >>> tokenizer.add_mwe(('in', 'spite', 'of'))
  >>> tokenizer.tokenize('In a little or a little bit or a lot in spite of'.split())
  ['In', 'a_little', 'or', 'a_little_bit', 'or', 'a_lot', 'in_spite_of']
  ```
  The longest match wins (`a_little_bit` beats `a_little`). Matching is **case-sensitive** ("In"
  wasn't changed), so lowercase tokens first.
- `separator` can be any string, e.g. `separator=' '` so `machine learning` stays readable.

## Project pattern (browser side, verified locally)
```python
mwe = MWETokenizer([tuple(p.split()) for p in multiword_skills], separator=" ")
mwe.tokenize(tok.tokenize("i do machine learning and scikit-learn, c#."))
# ['i', 'do', 'machine learning', 'and', 'scikit-learn', 'c#']
```
- It needs no downloaded data, so it works in Pyodide.
- Build the MWE list from `skills.json["multiword"]`, the same list the build used, so build and
  browser agree.
