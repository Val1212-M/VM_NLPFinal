# File system and bundling NLTK data

Sources:
- File system: https://pyodide.org/en/stable/usage/file-system.html
- FS API (Emscripten): https://emscripten.org/docs/api_reference/Filesystem-API.html
- Accessing files (Pyodide FAQ): https://pyodide.org/en/stable/usage/faq.html
- NLTK data: https://www.nltk.org/data.html

## Pyodide file system
- Pyodide's default file system is Emscripten **MEMFS**: in memory, lost on reload.
- JS API: `pyodide.FS.writeFile(path, data)`, `pyodide.FS.readFile(path)`, `pyodide.FS.mkdirTree(path)`.
  Python's normal `open()` sees the same files.
- **IDBFS** can persist to IndexedDB (`pyodide.FS.mount(pyodide.FS.filesystems.IDBFS, {}, dir)`,
  then `FS.syncfs`). That's optional caching; the browser's HTTP cache usually suffices.
- Archives: `pyodide.unpackArchive(buffer, "zip", { extractDir })` unpacks a fetched zip into the FS.

## NLTK data the browser needs (measured, nltk 3.9.4)
| Package | Zipped | Unpacked | Needed for |
|---|---|---|---|
| `stopwords` | 40 KB | 172 KB | English stopword list (198 words) |
| `punkt_tab` | 4.2 MB | 11 MB | `word_tokenize` / `sent_tokenize` |
- NLTK finds data through `nltk.data.path`. Lay files out as `<root>/corpora/stopwords/english` and
  `<root>/tokenizers/punkt_tab/english/...`.
- `nltk.download()` does not work offline-first in the browser (and fetches third-party URLs). **Don't
  call it.** Ship the data from our own origin instead.

## Recipe
1. At build time, copy only `corpora/stopwords/english` and `tokenizers/punkt_tab/english/`
   into `site/nltk_data/` (or ship one small zip). Better still, ship `stopwords` inside `skills.json` (docs/05 does this) and skip NLTK data files entirely.
2. In the worker: `fetch("/nltk_data.zip")` → `pyodide.unpackArchive(buf, "zip", {extractDir: "/nltk_data"})`.
3. In Python: `import nltk; nltk.data.path.insert(0, "/nltk_data")`.
4. Lighter option: skip punkt and use `RegexpTokenizer` with the project's skill-aware regex (see
   tokenizer parity, knowledge/nltk-expert/tokenizers.md). Then only stopwords (~40 KB) are needed.
