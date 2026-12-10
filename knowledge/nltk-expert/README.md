# Knowledge: nltk-expert ("Kit")

Read this index first, then open the note that matches the task. These are reference notes taken
from the official NLTK documentation (nltk.org) and from Pyodide's package list. Every note links
its sources. Facts were checked on 2026-12-10 against NLTK 3.9.4, the version Pyodide ships. Our
build pins `nltk==3.9.4` to match the browser.

| Note | Read it when the task involves |
|---|---|
| [tokenizers.md](tokenizers.md) | Splitting postings or résumés into tokens; `word_tokenize` vs `RegexpTokenizer`; tech terms like `c++`, `node.js` |
| [stopwords-freqdist.md](stopwords-freqdist.md) | Stopword filtering, `FreqDist`, `ConditionalFreqDist`, skill-demand counting |
| [collocations.md](collocations.md) | Finding multi-word skills ("machine learning") with bigram/trigram finders and association measures |
| [mwe-tokenizer.md](mwe-tokenizer.md) | Merging multi-word skills into single tokens when matching a résumé |
| [nltk-data-and-pyodide.md](nltk-data-and-pyodide.md) | `nltk.download`, `NLTK_DATA`, what data each component needs, running NLTK in the browser with Pyodide |

Project context: [docs/01-nltk.md](../../docs/01-nltk.md), [docs/05-architecture.md](../../docs/05-architecture.md).
