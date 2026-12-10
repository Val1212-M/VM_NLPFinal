# Stopwords, FreqDist and ConditionalFreqDist

Sources:
- NLTK Book ch. 2 (stopwords corpus, conditional frequency distributions): https://www.nltk.org/book/ch02.html
- FreqDist API: https://www.nltk.org/api/nltk.probability.FreqDist.html
- Verified locally with nltk 3.9.4 and the current `stopwords` data package (2026-12-10)

## Stopwords
- The book describes stopwords as "high-frequency words like *the*, *to* and *also* that we
  sometimes want to filter out of a document before further processing".
- Usage: `from nltk.corpus import stopwords; stopwords.words('english')`. Requires the `stopwords`
  data package.
- **Measured:** the current English list has **198** words. The package covers about 30 languages
  (english, spanish, french, german, …) and is only **40 KB zipped**.
- Project rule: add a **domain stoplist** for job-posting boilerplate (experience, team, ability,
  role, candidate, required, preferred, …). **Export the final list to JSON** at build time for the
  browser.

## FreqDist (subclass of `collections.Counter`)
Key API, from the docs:
- `FreqDist(samples)` builds counts; `fd[sample] += 1` increments one.
- `fd.N()` returns the total number of outcomes. `fd.B()` returns the number of bins (distinct
  samples), the same as `len(fd)`.
- `fd.most_common(n)`, `fd.freq(sample)` (count / N), `fd.max()`, `fd.hapaxes()` (samples seen
  once), `fd.tabulate()`, `fd.plot()` (needs matplotlib), `fd.pprint(maxlen=10)`.
- `update()` is overridden to keep the cached N correct, so use `fd.update(iterable)` rather than
  manipulating the dict.

### Document frequency for skill demand (project pattern)
```python
fd = FreqDist()
for toks in postings_tokens:          # one token list per posting
    fd.update(set(toks) & skill_vocab) # count each skill at most once per posting
pct = {s: 100 * n / len(postings_tokens) for s, n in fd.items()}
```

## ConditionalFreqDist
- Built from `(condition, sample)` pairs. From the book:
  `cfd = nltk.ConditionalFreqDist((genre, word) for genre in brown.categories() for word in brown.words(categories=genre))`
- `cfd[condition]` is a FreqDist. `cfd.tabulate(conditions=[...], samples=[...])` prints a table.
- Project use: `ConditionalFreqDist((job_family, skill) for posting in postings for skill in set(skills_of(posting)))`
  gives the top skills per job family.
