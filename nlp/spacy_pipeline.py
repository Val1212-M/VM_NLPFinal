"""spaCy half of the build (build time only; never copied to the browser).

What spaCy does here (docs/02-spacy.md):
* NER with en_core_web_sm: ORG -> companies, GPE/LOC -> locations, MONEY -> salary mentions.
* EntityRuler placed BEFORE "ner" (so the statistical NER keeps the ruler's spans) with
  phrase_matcher_attr="LOWER": SKILL / TOOL / SOFT_SKILL with canonical ids, JOB_TITLE, WORK_MODE.
  https://spacy.io/usage/rule-based-matching#entityruler
* Noun chunks (determiners stripped, lemmatised) -> skill candidates for the NLTK x spaCy merge.
  https://spacy.io/usage/linguistic-features#noun-chunks
* Lemmas -> a small variant->lemma map exported for the browser (replaces WordNet).
"""

from collections import Counter, defaultdict

import spacy

from nlp.textutils import ambiguous_ok

MODEL = "en_core_web_sm"
SKILL_LABELS = {"SKILL", "TOOL", "SOFT_SKILL"}
LOCATION_LABELS = {"GPE", "LOC"}
# Noun-chunk heads that are posting boilerplate, not skills.
CHUNK_STOP = {
    "experience", "ability", "team", "candidate", "role", "position", "job", "company", "year", "skill",
    "you", "we", "it", "they", "us", "who", "what", "that", "this", "which", "something", "anything",
    "lot", "way", "part", "thing", "day", "week", "time", "people", "member", "benefit", "office",
    "opportunity", "employer", "applicant", "consideration", "employment", "salary", "range", "point",
}
ENTITY_RULER_KEYS = {"label", "pattern", "id"}


def build_nlp(patterns):
    """Load the model and add the EntityRuler before NER (docs/02-spacy.md §2)."""
    nlp = spacy.load(MODEL)
    ruler = nlp.add_pipe("entity_ruler", before="ner", config={"phrase_matcher_attr": "LOWER"})
    clean = [{k: v for k, v in p.items() if k in ENTITY_RULER_KEYS} for p in patterns]
    # spaCy's tokenizer keeps a single capital plus period together ("R." like an initial), so
    # "experience in R." would never match {"ORTH": "R"}. Add the "R." form too.
    for p in patterns:
        if p.get("case_sensitive"):
            clean.append({"label": p["label"], "pattern": [{"ORTH": p["case_sensitive"] + "."}], "id": p["id"]})
    ruler.add_patterns(clean)
    return nlp


def _clean_org(text):
    text = text.strip(" .,'\"")
    for prefix in ("the ", "The "):
        if text.startswith(prefix):
            text = text[len(prefix):]
    return text


def analyse(nlp, texts, case_sensitive, skill_forms, protected_words, vocab_words, lemma_targets):
    """Run spaCy over the (normalised, original-cased) posting texts.

    Returns a list of per-posting dicts plus a lemma map and a word->lemma table.
    ``lemma_targets``: words that occur only inside multi-word skills ("pipeline"); the lemma map
    never produces a single-word skill (so "regressions" does not become "regression").
    ``case_sensitive``: {"R": "r", ...}; ambiguous ORTH hits are checked with the same
    textutils.ambiguous_ok rule the NLTK side uses.
    """
    cs_surface = set(case_sensitive)
    per_posting = []
    lemma_votes = defaultdict(Counter)
    word_lemma_votes = defaultdict(Counter)
    for doc in nlp.pipe(texts, batch_size=32):
        orgs, places, titles, skills, modes = set(), set(), set(), {}, set()
        money = 0
        for ent in doc.ents:
            if ent.label_ in SKILL_LABELS:
                surface = ent.text[:-1] if ent.text.endswith(".") else ent.text
                end = ent.start_char + len(surface)
                if surface in cs_surface and not ambiguous_ok(doc.text, ent.start_char, end):
                    continue
                skills[ent.ent_id_ or ent.text.lower()] = ent.label_
            elif ent.label_ == "ORG":
                name = _clean_org(ent.text)
                if name and name.lower() not in skill_forms and len(name) > 1:
                    orgs.add(name)
            elif ent.label_ in LOCATION_LABELS:
                # Keep proper-noun spans only: the small model sometimes tags a capitalised
                # common noun at the start of a line (e.g. "Perks") as GPE.
                toks = [t for t in ent if t.pos_ != "DET"]
                if toks and all(t.pos_ == "PROPN" for t in toks):
                    places.add(ent.text[4:] if ent.text.startswith("the ") else ent.text)
            elif ent.label_ == "JOB_TITLE":
                titles.add(ent.ent_id_ or ent.text)
            elif ent.label_ == "WORK_MODE":
                modes.add(ent.ent_id_)
            elif ent.label_ == "MONEY":
                money += 1
        chunks = set()
        for chunk in doc.noun_chunks:
            toks = [t for t in chunk if t.pos_ not in ("DET", "PRON", "CCONJ") and not t.is_punct]
            while toks and toks[0].pos_ in ("ADJ", "ADV", "NUM") and toks[0].lower_ not in vocab_words:
                toks = toks[1:]
            if not 2 <= len(toks) <= 4:
                continue
            if toks[-1].lemma_.lower() in CHUNK_STOP or any(t.like_num or not t.is_alpha for t in toks):
                continue
            if any(t.ent_type_ in ("ORG", "GPE", "LOC", "JOB_TITLE", "MONEY", "DATE") for t in toks):
                continue
            chunks.add(" ".join(t.lemma_.lower() for t in toks))
        for tok in doc:
            if not tok.is_alpha:
                continue
            low, lem = tok.lower_, tok.lemma_.lower()
            word_lemma_votes[low][lem] += 1
            if low != lem and lem in lemma_targets and low not in protected_words and tok.ent_type_ not in SKILL_LABELS:
                lemma_votes[low][lem] += 1
        per_posting.append({
            "orgs": sorted(orgs), "places": sorted(places), "titles": sorted(titles),
            "skills": dict(sorted(skills.items())), "modes": sorted(modes), "money": money,
            "chunks": sorted(chunks),
            "ents": [(e.start_char, e.end_char, e.label_) for e in doc.ents],
        })
    # Majority vote, ties broken alphabetically, so the map is deterministic.
    lemma_map = {w: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for w, c in sorted(lemma_votes.items())}
    word_lemma = {w: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for w, c in sorted(word_lemma_votes.items())}
    return per_posting, lemma_map, word_lemma
