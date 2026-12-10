# Collocations (multi-word skill discovery)

Source: NLTK HOWTO "Sample usage for collocations": https://www.nltk.org/howto/collocations.html

## Core API (from the HOWTO)
```python
import nltk
from nltk.collocations import *
bigram_measures  = nltk.collocations.BigramAssocMeasures()
trigram_measures = nltk.collocations.TrigramAssocMeasures()
finder = BigramCollocationFinder.from_words(tokens)       # also TrigramCollocationFinder, QuadgramCollocationFinder
finder.nbest(bigram_measures.pmi, 10)                     # top-n n-grams
finder.score_ngrams(bigram_measures.raw_freq)             # [(ngram, score), ...] sorted
finder.above_score(trigram_measures.raw_freq, threshold)  # n-grams above a minimum score
finder.ngram_fd                                           # the underlying FreqDist of n-grams
```
- You can build a finder from your own FreqDists: `BigramCollocationFinder(word_fd, bigram_fd)`.
- `from_words(tokens, window_size=N)` allows gaps between the words of an n-gram. For skills,
  keep the default (adjacent words only).
- The project uses `from_documents(list_of_token_lists)`, a class method on every finder that
  stops n-grams from crossing document boundaries. Verified present in nltk 3.9.4.

## Filtering (from the HOWTO)
- "While these words are highly collocated, the expressions are also very infrequent. Therefore it
  is useful to apply filters, such as ignoring all bigrams which occur less than three times":
  `finder.apply_freq_filter(3)`.
- `finder.apply_word_filter(lambda w: len(w) < 3 or w.lower() in ignored_words)` removes any
  n-gram that contains a matching word.
- `finder.apply_ngram_filter(lambda w1, w2, w3: 'and' in (w1, w3))` filters on the whole n-gram.
- "it is often important to remove low frequency candidates, as we lack sufficient evidence about
  their significance as collocations."

## Association measures
- Available: `raw_freq`, `pmi`, `likelihood_ratio`, `chi_sq`, `student_t` (and others).
- Scores are computed from contingency-table marginals `(n_ii, (n_ix, n_xi), n_xx)`. The HOWTO
  checks the values against Manning & Schütze and Dunning (1993).
- The HOWTO's PMI example on Genesis ranks rare proper names first. That's why PMI must be paired
  with a frequency filter.
- `nltk.metrics.spearman` (`ranks_from_scores`, `spearman_correlation`) can compare rankings from
  two measures. Good material for the evaluation section of the course report.

## Project decision
- Rank candidates with `likelihood_ratio`, after `apply_freq_filter(3)` (bigrams) or
  `apply_freq_filter(2)` (trigrams). Filter stopwords with `apply_word_filter`, **not** by deleting
  them from the token list (deleting creates fake adjacencies).
- Collocations are *candidates*. Keep one only if spaCy also sees it as a noun chunk, or it's in
  the seed taxonomy (see knowledge/spacy-expert).
