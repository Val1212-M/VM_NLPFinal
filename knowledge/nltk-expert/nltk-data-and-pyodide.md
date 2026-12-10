# NLTK data downloads and NLTK in Pyodide

Sources:
- Installing NLTK Data: https://www.nltk.org/data.html
- Packages built in Pyodide (314.0.8): https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- Pyodide file system: https://pyodide.org/en/stable/usage/file-system.html
- Sizes measured locally (2026-12-10)

## nltk.org: installing data
- Interactive: `nltk.download()`. Command line: `python -m nltk.downloader all`, or individual
  packages: `python -m nltk.downloader -d <dir> stopwords punkt_tab`.
- "You can use the `-d` flag to specify a different location (but if you do this, be sure to set
  the `NLTK_DATA` environment variable accordingly)."
- Manual install: create `nltk_data/` with subfolders (`corpora`, `tokenizers`, …), unzip the
  packages into them, and point `NLTK_DATA` at the top folder. Packages are published at
  `https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/<group>/<name>.zip`.

## Which components need data
| Component | Data package | Measured size | OK in the browser? |
|---|---|---|---|
| `RegexpTokenizer`, `WhitespaceTokenizer`, `wordpunct_tokenize` | none | 0 | ✅ |
| `MWETokenizer` | none | 0 | ✅ |
| `FreqDist`, `ConditionalFreqDist`, collocation finders, `edit_distance` | none | 0 | ✅ |
| `PorterStemmer` | none | 0 | ✅ (but stems `pandas` to `panda`; never stem tech names) |
| `stopwords` corpus | `stopwords` | 40 KB zip / 172 KB unpacked | ✅ possible, but exporting the list to JSON is simpler |
| `word_tokenize`, `sent_tokenize` | `punkt_tab` | 4.2 MB zip / 11 MB unpacked | ❌ too heavy; build time only |
| `WordNetLemmatizer` | `wordnet` | large | ❌ use spaCy lemma map from the build instead |

## Pyodide
- Pyodide 314.0.8 includes **`nltk 3.9.4`** as a prebuilt package, loaded with
  `await pyodide.loadPackage("nltk")` or `micropip.install("nltk")`. The `regex` dependency is
  also prebuilt.
- **No NLTK corpora are included.** `nltk.download()` in the browser would need network access
  and a writable directory, so don't call it. Either:
  1. (preferred) load JSON produced at build time (stopwords, skills, aliases, lemma map), or
  2. ship a small data zip as a static file, `fetch` it, unpack it into Pyodide's in-memory
     file system (see knowledge/pyodide-engineer), and set
     `nltk.data.path.append('/home/pyodide/nltk_data')`.
- The default Pyodide file system is MEMFS, which is in-memory and lost on reload. Nothing the user
  pastes is persisted.
