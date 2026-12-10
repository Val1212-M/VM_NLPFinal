"""Shared tokenizer and skill extractor for the Résumé ↔ Job Posting Matcher.

This file is copied byte for byte to ``site/py/textutils.py`` by ``scripts/build_index.py``.
The Netlify build (CPython 3.12) and the browser (Pyodide 314.0.8, Python 3.14) therefore run
exactly the same code, so a skill found at build time and a skill found in the résumé always
have the same string form (tokenizer parity, docs/05-architecture.md §1).

Rules for this file:
* No spaCy imports and no NLTK component that needs downloaded data (no stopwords corpus,
  no punkt, no wordnet). Only RegexpTokenizer, MWETokenizer and PorterStemmer are used; they
  need no data files (https://www.nltk.org/api/nltk.tokenize.html,
  https://www.nltk.org/api/nltk.stem.porter.html).
* Pure standard library otherwise. Everything data-driven (vocabulary, aliases, stopwords,
  lemma map) comes from ``skills.json`` produced by the build.
"""

import re
import unicodedata

from nltk.stem.porter import PorterStemmer
from nltk.tokenize import MWETokenizer, RegexpTokenizer

# A "skill token": lowercase input, keeps c++, c#, node.js, .net, scikit-learn, ci/cd whole.
# Source: docs/01-nltk.md §1 (RegexpTokenizer pattern).
SKILL_TOKEN = r"\.?[a-z0-9][a-z0-9+#]*(?:[./\-][a-z0-9+#]+)*"
_TOKENIZER = RegexpTokenizer(SKILL_TOKEN)
_STEMMER = PorterStemmer()

# Porter stems that collide with a soft skill but mean something else ("community" -> "commun").
STEM_EXCLUDE = frozenset({"community", "communities", "communal", "commune"})

_QUOTES = {
    "‘": "'", "’": "'", "“": '"', "”": '"',
    "–": "-", "—": "-", "−": "-", " ": " ",
}


def normalise(text):
    """Unicode-normalise (NFKC), straighten quotes/dashes. Keeps the original case."""
    text = unicodedata.normalize("NFKC", text or "")
    return "".join(_QUOTES.get(ch, ch) for ch in text)


def raw_tokens(text):
    """Lowercase and tokenize with the shared SKILL_TOKEN regex."""
    return _TOKENIZER.tokenize(normalise(text).lower())


def split_compounds(tokens, keep=frozenset()):
    """Split 'python/sql' or 'sql-based' into parts unless the whole token is a known skill
    form (e.g. 'ci/cd', 'scikit-learn', 'a/b')."""
    out = []
    for tok in tokens:
        if tok in keep or ("/" not in tok and "-" not in tok):
            out.append(tok)
            continue
        out.extend(p for p in re.split(r"[/\-]", tok) if p)
    return out


def tokenize(text, keep=frozenset()):
    """The one tokenizer used by the build (collocations, FreqDist) and the browser."""
    return split_compounds(raw_tokens(text), keep)


_SENT_START = re.compile(r"(?:[.!?\n\u2022]\s*|\n\s*[-*\u2022]\s*)$")


def ambiguous_ok(text, start, end):
    """Context rule for case-sensitive ambiguous skills (R, Go, C, Excel).

    ``text[start:end]`` is an exact-case hit such as "Go". Reject it when it is glued to
    '&', '-', '+', '#', '.', "'" (R&D, C-suite, Go-to-market, C++), when it is followed by
    " to " (Go to market), or when it starts a sentence/line and is not followed by list
    punctuation (e.g. "Excel at..." or "Go beyond...")."""
    before = text[max(0, start - 1):start]
    after = text[end:end + 1]
    if before and (before.isalnum() or before in "&-+#."):
        return False
    if after and (after.isalnum() or after in "&-+#'"):
        return False
    if after == "." and text[end + 1:end + 2].isalnum():
        return False
    tail = text[end:end + 4].lower()
    if tail.startswith(" to ") or tail.startswith(" to\n"):
        return False
    head = text[max(0, start - 40):start]
    if start == 0 or _SENT_START.search(head) or re.fullmatch(r"\s*[-*\u2022]?\s*", head):
        nxt = text[end:end + 2].strip()[:1]
        if nxt not in {",", "/", ")", "(", ";", ""} and text[end:end + 1] != "\n":
            return False
    return True


def case_sensitive_hits(text, case_sensitive):
    """Find case-sensitive skills. ``case_sensitive`` maps exact surface form -> skill id,
    e.g. {"R": "r", "Go": "go", "C": "c", "Excel": "excel"}. Returns {skill_id: [start, ...]}."""
    text = normalise(text)
    hits = {}
    for surface, sid in case_sensitive.items():
        for m in re.finditer(r"(?<![A-Za-z0-9])" + re.escape(surface) + r"(?![A-Za-z0-9])", text):
            if ambiguous_ok(text, m.start(), m.end()):
                hits.setdefault(sid, []).append(m.start())
    return hits


class SkillIndex:
    """Matches skills in free text using the build's ``skills.json`` dictionary.

    Pipeline (all NLTK, no downloaded data):
    RegexpTokenizer -> compound split -> lemma map -> MWETokenizer -> alias map -> vocab,
    plus a case-sensitive pass for ambiguous skills and a Porter-stem pass for soft skills.
    """

    def __init__(self, data):
        self.vocab = set(data["vocab"])
        self.aliases = dict(data.get("aliases", {}))
        self.case_sensitive = dict(data.get("case_sensitive", {}))
        self.category = dict(data.get("category", {}))
        self.lemma_map = dict(data.get("lemma_map", {}))
        self.ambiguous = set(self.case_sensitive.values())
        forms = set(self.vocab) | set(self.aliases)
        # Single tokens that contain '/' or '-' and must not be split.
        self.keep = frozenset(
            t for f in forms for t in f.split(" ") if "/" in t or "-" in t
        )
        # Single-token surface forms must never be lemmatised ('pandas' must stay 'pandas').
        self.protected = frozenset(t for f in forms for t in f.split(" "))
        phrases = sorted({tuple(f.split(" ")) for f in forms if " " in f})
        self.mwe = MWETokenizer(phrases, separator=" ")
        soft = sorted(s for s in self.vocab if self.category.get(s) == "soft")
        soft_forms = [(f, self.aliases.get(f, f)) for f in sorted(forms)
                      if self.aliases.get(f, f) in soft]
        self.soft_stems = sorted(
            {(tuple(_STEMMER.stem(w) for w in f.split(" ")), sid) for f, sid in soft_forms},
            key=lambda x: (-len(x[0]), x),
        )

    def tokens(self, text):
        """Tokens after compound split, lemma map and MWE merge (aliases not yet applied)."""
        toks = tokenize(text, self.keep)
        toks = [t if t in self.protected else self.lemma_map.get(t, t) for t in toks]
        return self.mwe.tokenize(toks)

    def canonical(self, tok):
        return self.aliases.get(tok, tok)

    def extract(self, text):
        """Return the sorted list of canonical skill ids found in ``text``."""
        found = set()
        toks = self.tokens(text)
        for tok in toks:
            sid = self.canonical(tok)
            if sid in self.vocab and not (tok == sid and sid in self.ambiguous):
                found.add(sid)
        found.update(case_sensitive_hits(text, self.case_sensitive))
        # Soft skills: compare Porter stems so 'communicating' matches 'communication'.
        flat = [w for t in toks for w in t.split(" ")]
        stems = [None if w in STEM_EXCLUDE else _STEMMER.stem(w) for w in flat]
        for seq, sid in self.soft_stems:
            n = len(seq)
            if sid in found:
                continue
            for i in range(len(stems) - n + 1):
                if tuple(stems[i:i + n]) == seq:
                    found.add(sid)
                    break
        return sorted(found)
