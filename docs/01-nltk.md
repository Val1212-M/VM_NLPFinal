# 01 · What NLTK does best in the Résumé ↔ Job Posting Matcher

NLTK is a toolkit of small, transparent, mostly pure-Python building blocks. In this app it does the
**statistics and the matching**: tokenizing, removing stopwords, counting skills with `FreqDist`,
finding multi-word skills with collocations, and matching skill phrases in the résumé.

NLTK is also the library we can run **inside the browser**: Pyodide 314.0.8 ships `nltk 3.9.4` as a
prebuilt package (see [04-netlify-and-pyodide.md](04-netlify-and-pyodide.md)). That makes it the
résumé-side engine.

Versions checked on 2026-12-10: NLTK 3.10.4 on PyPI (Python ≥ 3.10) and NLTK 3.9.4 in Pyodide.
Pin the build to the same minor version the browser uses (`nltk==3.9.4`) so tokenization behaves
the same in both places.

---

## 1. Tokenizing

| Tokenizer | Needs downloaded data? | Use it for |
|---|---|---|
| `nltk.word_tokenize` | **Yes**: `punkt_tab` (the resource name since NLTK 3.9; the old `punkt` pickle is no longer loaded) | Build time only, if at all |
| `nltk.sent_tokenize` | **Yes**: `punkt_tab` | Splitting postings into sentences at build time |
| `RegexpTokenizer(pattern)` | No | **Recommended for both sides.** You control what a "skill token" looks like |
| `wordpunct_tokenize` | No | Quick baseline, but it splits `c++` into `c`, `++` |
| `MWETokenizer` | No | Merging multi-word skills after tokenizing (see §5) |

Tech skills break general-purpose tokenizers: `C++`, `C#`, `.NET`, `Node.js`, `scikit-learn`, `CI/CD`.
Use one regex tokenizer that keeps these whole, and use **the same function at build time and in the
browser**:

```python
from nltk.tokenize import RegexpTokenizer

# lowercase first; keeps c++, c#, node.js, scikit-learn, ci/cd, .net
SKILL_TOKEN = r"\.?[a-z0-9][a-z0-9+#]*(?:[./\-][a-z0-9+#]+)*"
tokenizer = RegexpTokenizer(SKILL_TOKEN)

tokenizer.tokenize("Built ML pipelines in Python, C++ and Node.js; CI/CD on .NET".lower())
# ['built', 'ml', 'pipelines', 'in', 'python', 'c++', 'and', 'node.js', 'ci/cd', 'on', '.net']
```

## 2. Stopwords

```python
from nltk.corpus import stopwords          # needs: nltk.download("stopwords")
STOP = set(stopwords.words("english"))
STOP |= {"experience", "work", "team", "strong", "ability", "including", "etc", "years",
         "candidate", "role", "position", "job", "company", "required", "preferred"}  # posting boilerplate
```

* The English list has 198 words (measured with nltk 3.9.4). Postings need a **domain stoplist** on top of it (the words
  above). Without it, the top of the `FreqDist` is "experience", "team", "work".
* **Do not delete stopwords before building n-grams.** Deleting them first creates bigrams that never
  appeared in the text: "experience **with** data" turns into the bigram `experience data`. Filter
  with `finder.apply_word_filter` instead (§4).
* For the browser: the stopword list is plain data. **Export it to JSON at build time** and load that
  JSON in Pyodide, so the browser never has to download `nltk_data`.

## 3. `FreqDist`: finding the most in-demand skills

We want **document frequency** ("in how many postings does `python` appear?"), not raw token counts.
Otherwise one posting that says "Python" ten times outweighs ten postings that say it once.

```python
from nltk import FreqDist

def skill_doc_freq(postings_tokens, skill_vocab):
    fd = FreqDist()
    for toks in postings_tokens:                # one list of (MWE-merged) tokens per posting
        fd.update(set(toks) & skill_vocab)      # set(): count each skill at most once per posting
    return fd

fd = skill_doc_freq(postings_tokens, skill_vocab)
top = [(s, n, round(100 * n / len(postings_tokens), 1)) for s, n in fd.most_common(25)]
# [('python', 41, 82.0), ('sql', 37, 74.0), ('machine learning', 22, 44.0), ...]
```

Useful extras:

* `fd.most_common(n)` gives the "Top in-demand skills" chart.
* `ConditionalFreqDist((title_group, skill) ...)` gives top skills **per job family** (Data Analyst
  vs. Data Engineer). It's cheap to add and it impresses.
* A plain `FreqDist` over all non-stopword tokens, *before* filtering by the skill vocabulary, is a
  good way to **discover** skills missing from the vocabulary.

## 4. Bigram and trigram collocations for multi-word skills

Collocations find word pairs and triples that occur together more often than chance would predict,
such as "machine learning", "power bi", "natural language processing" and "google cloud platform".
They are the main way NLTK **grows the skill vocabulary** from the postings themselves.

```python
from nltk.collocations import (BigramCollocationFinder, BigramAssocMeasures,
                               TrigramCollocationFinder, TrigramAssocMeasures)

bam, tam = BigramAssocMeasures(), TrigramAssocMeasures()

# from_documents keeps n-grams from spanning two postings
bf = BigramCollocationFinder.from_documents(postings_tokens)
bf.apply_freq_filter(3)                                          # seen in ≥ 3 places
bf.apply_word_filter(lambda w: w in STOP or len(w) < 2 and w not in {"r", "c"})
bigrams = bf.score_ngrams(bam.likelihood_ratio)[:100]            # [(('machine','learning'), 812.4), ...]

tf = TrigramCollocationFinder.from_documents(postings_tokens)
tf.apply_freq_filter(2)
tf.apply_word_filter(lambda w: w in STOP)
trigrams = tf.nbest(tam.likelihood_ratio, 50)
```

Choosing an association measure:

| Measure | Behaviour | Verdict |
|---|---|---|
| `raw_freq` | Ranks frequent pairs first, including junk like "you will" | Baseline only |
| `pmi` | Strongly favours **rare** pairs; one-off typos float to the top | Use only together with `apply_freq_filter` |
| `likelihood_ratio` | Balances frequency and association, and copes with small corpora | **Default choice** |
| `chi_sq`, `student_t` | Alternatives worth showing in the report | Optional |

Collocations are **candidates, not skills**. "Equal opportunity" and "fast paced" will rank highly.
Keep only candidates that also pass a spaCy check (a noun chunk, or a match against the EntityRuler
skill list; see [02-spacy.md](02-spacy.md)) or that are on a small allow-list. This hand-off is the
main NLTK × spaCy integration point.

## 5. Matching skill phrases in a résumé (runs in the browser)

The browser receives `skills.json` (vocabulary, aliases, demand percentages) from the build. It then
runs this NLTK-only pipeline on the pasted résumé:

```python
from nltk.tokenize import RegexpTokenizer, MWETokenizer

tok = RegexpTokenizer(SKILL_TOKEN)

# multi-word skills from the build, e.g. [["machine","learning"], ["power","bi"]]
mwe = MWETokenizer([tuple(p.split()) for p in multiword_skills], separator=" ")

def resume_skills(text, vocab, aliases):
    tokens = mwe.tokenize(tok.tokenize(text.lower()))      # 'machine learning' becomes one token
    tokens = [aliases.get(t, t) for t in tokens]           # 'js' -> 'javascript', 'k8s' -> 'kubernetes'
    return set(tokens) & vocab

have = resume_skills(resume_text, vocab, aliases)
missing = [s for s, pct in top_skills if s not in have]   # ranked by market demand
coverage = sum(pct for s, pct in top_skills if s in have) / sum(pct for _, pct in top_skills)
```

Pitfalls the team must handle:

* **Ambiguous short skills**: `r`, `c`, `go`, `rust`, `swift`, `spark`. In plain English text "go"
  is a verb. Either match these case-sensitively (`Go`, `R`) on a second, non-lowercased pass, or
  require a context word nearby ("go language", "golang", "r studio").
* **Variants**: "Postgres" vs. "PostgreSQL", "ML" vs. "machine learning". Put these in an alias map.
  spaCy's EntityRuler `id` field produces that map at build time (see 02).
* **Inflection** ("communicating" vs. "communication"): `nltk.stem.PorterStemmer` needs **no
  downloaded data**, so it works in Pyodide. Stem both sides only for soft skills. Never stem tech
  names ("pandas" must not become "panda").
* **Fuzzy or typo matching** (optional): `nltk.edit_distance(a, b) <= 1` for tokens of 6 or more
  characters.

## 6. NLTK data downloads

| Resource | Size | Where it's needed | Plan |
|---|---|---|---|
| `stopwords` | small | build | `python -m nltk.downloader -d ./nltk_data stopwords`, then export to JSON for the browser |
| `punkt_tab` | small | build, only if `sent_tokenize`/`word_tokenize` is used | Download at build time |
| `wordnet` | large (tens of MB unzipped) | `WordNetLemmatizer` | **Avoid.** Use spaCy lemmas at build time instead |

Set `NLTK_DATA=./nltk_data` in the Netlify build environment, or pass `-d`. The browser side uses
**only** tokenizers that need no data (`RegexpTokenizer`, `MWETokenizer`, `PorterStemmer`, `FreqDist`,
`edit_distance`), plus JSON produced by the build.

## 7. Summary: where NLTK owns the work

| Task | Where it runs |
|---|---|
| Regex tokenization (shared function) | Build and browser |
| Stopword plus domain-stopword filtering | Build (list exported to the browser) |
| `FreqDist` / `ConditionalFreqDist` skill demand | Build |
| Bigram/trigram collocations, giving candidate multi-word skills | Build |
| `MWETokenizer` résumé matching, alias mapping, stemming soft skills | **Browser (Pyodide)** |
| Have / missing / coverage score | **Browser (Pyodide)** |

References: NLTK book ch. 1 and 3 (FreqDist, tokenization), the NLTK collocations HOWTO
(<https://www.nltk.org/howto/collocations.html>) and the `nltk.tokenize.mwe` API docs.
