# NLTK tokenizers

Sources:
- nltk.tokenize package: https://www.nltk.org/api/nltk.tokenize.html
- RegexpTokenizer: https://www.nltk.org/api/nltk.tokenize.regexp.html
- Verified locally with nltk 3.9.4 (2026-12-10)

## What the docs say
- `nltk.tokenize.word_tokenize(text)` and `sent_tokenize(text)` are the recommended defaults. They
  rely on the **Punkt** sentence model, which comes from the `punkt_tab` data package. Example from
  the docs:
  `sent_tokenize(s)` → `['Good muffins cost $3.88\nin New York.', 'Please buy me\ntwo of them.', 'Thanks.']`
- Tokenizers implement `TokenizerI`: `tokenize(s)`, `tokenize_sents(...)` and `span_tokenize(s)`.
  `span_tokenize` yields `(start, end)` character offsets, which is useful for highlighting matched
  skills in the résumé.
- `RegexpTokenizer(pattern, gaps=False, discard_empty=True, flags=re.UNICODE|re.MULTILINE|re.DOTALL)`.
  With `gaps=False` the pattern describes the **tokens**; with `gaps=True` it describes the
  **separators**.
- Other data-free tokenizers: `WhitespaceTokenizer`, `WordPunctTokenizer` / `wordpunct_tokenize`
  (splits on `\w+|[^\w\s]+`, so `c++` becomes `c`, `++`), and `TweetTokenizer` (`nltk.tokenize.casual`).

## Verified behaviour (local run, nltk 3.9.4)
```python
>>> nltk.word_tokenize('Python, C++ and Node.js; CI/CD.')       # needs punkt_tab
['Python', ',', 'C++', 'and', 'Node.js', ';', 'CI/CD', '.']
>>> RegexpTokenizer(r"\.?[a-z0-9][a-z0-9+#]*(?:[./\-][a-z0-9+#]+)*").tokenize(
...     'built ml pipelines in python, c++ and node.js; ci/cd on .net')
['built', 'ml', 'pipelines', 'in', 'python', 'c++', 'and', 'node.js', 'ci/cd', 'on', '.net']
```

## Decision for this project
- Use **one `RegexpTokenizer` pattern** (in `nlp/textutils.py`) on both the build and the browser.
  It needs no downloaded data, so it runs unchanged in Pyodide.
- `word_tokenize` handles tech terms well too, but needs `punkt_tab`. That download is **4.2 MB
  zipped / 11 MB unpacked** (measured), which is too heavy to ship to the browser. Use it at build
  time only, if at all.
- Lowercase before regex tokenizing. Keep a second, case-sensitive pass for ambiguous short skills
  (`R`, `Go`, `C`).
