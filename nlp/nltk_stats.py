"""NLTK half of the build (build time). docs/01-nltk.md §2-§4.

* Stopwords: NLTK English stopword corpus (198 words) + a domain stoplist.
* Collocations: Bigram/TrigramCollocationFinder.from_documents, freq filter, stopword word
  filter (applied to n-grams, never deleted before n-gram building), likelihood ratio.
  https://www.nltk.org/howto/collocations.html
* FreqDist: document frequency of skills (each skill counted once per posting) and of plain
  non-stopword words. ConditionalFreqDist by job family. https://www.nltk.org/api/nltk.probability.html
"""

from pathlib import Path

from nltk import ConditionalFreqDist, FreqDist
from nltk.collocations import (BigramAssocMeasures, BigramCollocationFinder,
                               TrigramAssocMeasures, TrigramCollocationFinder)

ROOT = Path(__file__).resolve().parent.parent


def load_stopwords():
    """Return (english_stopwords, source). Prefer the NLTK corpus (downloaded at build time into
    ./nltk_data by the netlify.toml command); fall back to the vendored copy of the same list."""
    try:
        import nltk
        local = ROOT / "nltk_data"
        if local.is_dir() and str(local) not in nltk.data.path:
            nltk.data.path.insert(0, str(local))
        from nltk.corpus import stopwords
        words = stopwords.words("english")
        return sorted(set(words)), "nltk.corpus.stopwords (english)"
    except LookupError:
        path = ROOT / "data" / "nltk_stopwords_english.txt"
        words = [w.strip() for w in path.read_text(encoding="utf-8").splitlines() if w.strip()]
        return sorted(set(words)), "data/nltk_stopwords_english.txt (vendored copy of the NLTK list)"


def _word_ok(stop):
    def bad(w):
        return w in stop or len(w) < 2 or w.isdigit() or not any(ch.isalpha() for ch in w)
    return bad


def collocations(docs_tokens, stop, n_bigrams=40, n_trigrams=25, min_bigram=5, min_trigram=4):
    """Likelihood-ratio collocations over all postings (n-grams never span two postings)."""
    bad = _word_ok(stop)
    bf = BigramCollocationFinder.from_documents(docs_tokens)
    bf.apply_freq_filter(min_bigram)
    bf.apply_word_filter(bad)
    bigrams = bf.score_ngrams(BigramAssocMeasures.likelihood_ratio)
    bigrams = sorted(bigrams, key=lambda x: (-x[1], x[0]))[:n_bigrams]
    tf = TrigramCollocationFinder.from_documents(docs_tokens)
    tf.apply_freq_filter(min_trigram)
    tf.apply_word_filter(bad)
    trigrams = tf.score_ngrams(TrigramAssocMeasures.likelihood_ratio)
    trigrams = sorted(trigrams, key=lambda x: (-x[1], x[0]))[:n_trigrams]
    return ([(" ".join(g), round(s, 1), bf.ngram_fd[g]) for g, s in bigrams],
            [(" ".join(g), round(s, 1), tf.ngram_fd[g]) for g, s in trigrams])


def top_words(docs_tokens, stop, n=30):
    """FreqDist over non-stopword tokens (document frequency): the 'top skill words' view."""
    bad = _word_ok(stop)
    fd = FreqDist()
    for toks in docs_tokens:
        fd.update({t for t in toks if not bad(t)})
    return sorted(fd.items(), key=lambda kv: (-kv[1], kv[0]))[:n]


def skill_demand(skill_sets):
    """Document-frequency FreqDist of skills, one set of skill ids per posting."""
    fd = FreqDist()
    for s in skill_sets:
        fd.update(set(s))
    return fd


def family_demand(families, skill_sets):
    """ConditionalFreqDist: family -> skill document frequency."""
    return ConditionalFreqDist((fam, sk) for fam, s in zip(families, skill_sets) for sk in set(s))
