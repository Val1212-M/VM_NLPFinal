# 02 · What spaCy does best in the Résumé ↔ Job Posting Matcher

spaCy is an industrial NLP pipeline: one call gives you tokens, part-of-speech tags, a dependency
parse, lemmas and named entities, and you can plug in rules. In this app spaCy does the
**linguistic structure** work on the job postings. It finds companies, locations and job titles,
proposes skill candidates through noun chunks, recognises known skills and tools with an
EntityRuler, and normalises words with lemmas.

**Where spaCy runs:** at **build time on Netlify** (Python 3.x). Its results are written to static
JSON that the browser uses. spaCy is **not** a prebuilt Pyodide package; see
[04-netlify-and-pyodide.md](04-netlify-and-pyodide.md) for why running it in the browser is only a
stretch goal.

Checked on 2026-12-10: spaCy 3.8.21 (Python 3.10–3.15) and `en_core_web_sm` 3.8.0. Every snippet
below was run against these versions, and the output shown is real.

---

## 0. Setup (Netlify build)

```text
# requirements.txt
spacy==3.8.21
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
nltk==3.9.4
```

Pinning the model as a direct wheel URL avoids a separate `python -m spacy download` step and keeps
builds reproducible. `en_core_web_sm` (about 12 MB) is enough: we need the parser for noun chunks
and NER for ORG/GPE. `_md`/`_lg` add word vectors, which would only matter for similarity (optional
stretch; see §6).

Default pipeline: `['tok2vec', 'tagger', 'parser', 'attribute_ruler', 'lemmatizer', 'ner']`.

## 1. Named entities: companies, locations, dates, money

The pretrained English NER labels we use:

| Label | Use in the app |
|---|---|
| `ORG` | Hiring companies, which feed the "Top employers" table. Also fallback when there's no company column |
| `GPE` / `LOC` | Cities, states, countries, which feed "Where the jobs are" |
| `DATE` | Posting or deadline dates (minor) |
| `MONEY` | Salary mentions, e.g. "$120,000" (nice-to-have stat) |
| `PRODUCT` | Sometimes catches tools (unreliable; the EntityRuler handles tools) |

There is **no `JOB_TITLE` and no `SKILL` label** in the pretrained models. We add both with an
EntityRuler (§2).

Known weakness: the small model often tags tech words as `ORG` or `GPE`. Without the ruler,
"Node.js" came back as **GPE**, and "AWS" or "Python" are often **ORG**. Putting the EntityRuler
**before** `ner` fixes this, because `ner` keeps entities that are already set.

**Casing matters.** NER relies heavily on capital letters:

```text
"Google is hiring a sales specialist in Mountain View, California."
  -> [('Google','ORG'), ('Mountain View','GPE'), ('California','GPE')]
"google is hiring a sales specialist in mountain view california"
  -> [('google','ORG'), ('california','GPE')]          # Mountain View lost
```

So **feed spaCy the original-cased text**. Lowercase only for NLTK counting. The candidate
Hugging Face dataset is already lowercased (see [03-dataset.md](03-dataset.md)), which is one more
reason to use a hand-curated, properly cased sample in the repo.

## 2. EntityRuler for SKILL, TOOL and JOB_TITLE

This is spaCy's strongest contribution to the app: a deterministic, explainable skill recogniser
that uses the full pipeline's tokenizer and attributes.

```python
import spacy

nlp = spacy.load("en_core_web_sm")
ruler = nlp.add_pipe("entity_ruler", before="ner",
                     config={"phrase_matcher_attr": "LOWER"})   # case-insensitive phrase patterns

ruler.add_patterns([
    # phrase patterns: a plain string, tokenized by spaCy itself
    {"label": "SKILL", "pattern": "machine learning", "id": "machine learning"},
    {"label": "SKILL", "pattern": "python",           "id": "python"},
    {"label": "SKILL", "pattern": "power bi",         "id": "power bi"},
    {"label": "SKILL", "pattern": "node.js",          "id": "node.js"},
    {"label": "SKILL", "pattern": "nodejs",           "id": "node.js"},   # alias -> same id
    {"label": "SKILL", "pattern": "c++",              "id": "c++"},
    {"label": "SKILL", "pattern": "aws",              "id": "aws"},
    {"label": "SKILL", "pattern": "amazon web services", "id": "aws"},    # alias -> same id
    # token pattern: a family of job titles
    {"label": "JOB_TITLE", "pattern": [
        {"LOWER": {"IN": ["senior", "junior", "lead", "staff", "principal"]}, "OP": "?"},
        {"LOWER": {"IN": ["data", "software", "machine", "ml", "backend", "frontend"]}},
        {"LOWER": "learning", "OP": "?"},
        {"LOWER": {"IN": ["engineer", "scientist", "analyst", "developer"]}}]},
])

doc = nlp("Acme Analytics in Austin, Texas is hiring a Senior Data Scientist with Python, "
          "Power BI, Node.js, C++ and Amazon Web Services experience to build machine "
          "learning models. Apply by March 1.")
for e in doc.ents:
    print(e.text, e.label_, e.ent_id_)
```

Real output:

```text
Acme Analytics        ORG
Austin                GPE
Texas                 GPE
Senior Data Scientist JOB_TITLE
Python                SKILL  python
Power BI              SKILL  power bi
Node.js               SKILL  node.js
C++                   SKILL  c++
Amazon Web Services   SKILL  aws
machine learning      SKILL  machine learning
March 1               DATE
```

Lessons from testing:

* **Prefer phrase (string) patterns for tech names.** spaCy's tokenizer keeps `Node.js`, `C++` and
  `.NET` as **one token**, but splits `C#` into `C`, `#` and `scikit-learn` into `scikit`, `-`,
  `learn`. A string pattern is tokenized the same way as the text, so it always lines up. A
  hand-written token pattern like `[{"LOWER":"node"},{"ORTH":"."},{"LOWER":"js"}]` **silently never
  matches**.
* **`"id"` is the normalisation hook.** Every alias carries the canonical skill name in
  `ent.ent_id_`. Export `{alias: id}` as the browser's alias map, so NLTK in the browser uses the
  same canonical names.
* `phrase_matcher_attr: "LOWER"` makes string patterns case-insensitive. Keep ambiguous short
  skills (`R`, `Go`, `C`) as **case-sensitive token patterns** (`{"ORTH": "R"}`) or they will match
  the word "go".
* Patterns can live in `skills.jsonl`, loaded with `ruler.from_disk("skills.jsonl")`. That one file
  is the single source of truth for the skill vocabulary, shared with the browser.
* Optional labels: `TOOL` (software/platforms) vs. `SKILL` (methods/concepts), and `SOFT_SKILL`
  ("communication", "stakeholder management"). These give nicer charts in the UI.

Seed vocabulary: start from a hand-written list of about 150–300 skills. Grow it with NLTK
collocations and spaCy noun chunks (§3). The `job_skills` column of the `lukebarousse/data_jobs`
dataset is also a good list of real skill names (see 03).

## 3. Noun chunks: discovering skill candidates

`doc.noun_chunks` returns base noun phrases. From the sentence above:

```text
['Acme Analytics', 'Austin', 'Texas', 'a Senior Data Scientist', 'Python', 'Power BI',
 'Node.js', 'C++', 'Amazon Web Services', 'experience', 'machine learning models', 'March']
```

How to use it:

1. Strip determiners and generic heads: drop leading `DET`/`PRON` tokens, and drop chunks whose
   root lemma is in a stoplist (`experience`, `ability`, `team`, `candidate`).
2. Count the remaining chunks (lemmatized and lowercased) across all postings.
3. **Cross-check with NLTK collocations.** A phrase that is *both* a frequent noun chunk *and* a
   high likelihood-ratio bigram or trigram ("machine learning", "data pipelines", "version
   control") is a strong skill candidate. It goes into a `candidates.json` for human review, or
   straight into the vocabulary if it clears a threshold.

This combination is the core **NLTK × spaCy** idea of the project. NLTK's statistics say a phrase
is *frequent and cohesive*; spaCy's grammar says it is *a noun phrase*. Together they give a much
cleaner list than either does alone.

## 4. Lemmas

`token.lemma_` normalises inflections using POS-aware rules and lookups:
`hiring → hire`, `models → model`, `pipelines → pipeline`, `managed → manage`.

Uses:

* Normalise noun-chunk candidates (`data pipelines` → `data pipeline`) before counting.
* Build a **variant → canonical map** for soft skills and verbs ("communicating",
  "communicates" → "communicate"). Export it as JSON so the browser can apply it without spaCy.
  This replaces NLTK's `WordNetLemmatizer`, which would need the large `wordnet` download.
* Patterns can match on lemma: `{"LEMMA": "deploy"}` catches deploy/deployed/deploying.

Don't lemmatize tech names (`pandas` must not become `panda`). Apply lemmas only to tokens that
aren't already SKILL entities.

## 5. Efficient processing at build time

```python
docs = nlp.pipe(texts, batch_size=32)                      # stream, don't call nlp() in a loop
# need only entities + chunks? keep the parser; nothing to disable for the sm model
for doc, meta in zip(docs, postings):
    companies = {e.text for e in doc.ents if e.label_ == "ORG"}
    places    = {e.text for e in doc.ents if e.label_ in ("GPE", "LOC")}
    titles    = {e.text for e in doc.ents if e.label_ == "JOB_TITLE"}
    skills    = {e.ent_id_ or e.text.lower() for e in doc.ents if e.label_ in ("SKILL", "TOOL")}
```

A few hundred postings with `en_core_web_sm` take seconds on a Netlify build machine, nowhere near
build time limits.

## 6. Optional extras (if time allows)

* `Matcher` with dependency info, e.g. `"experience with X"`, `"proficient in X"`, `"knowledge of X"`,
  to pull out what follows these phrases as a candidate skill.
* `displacy.render(doc, style="ent")` at build time, saved as static HTML, gives a "see how spaCy
  read this posting" page. Good for the class demo.
* `en_core_web_md` vectors give a job-to-résumé similarity score. Larger download; build time only.

## 7. Summary: where spaCy owns the work

| Task | Where it runs | Output file |
|---|---|---|
| NER: ORG, GPE/LOC, MONEY, DATE | Build | `postings.json` (per posting), `stats.json` (top companies/places) |
| EntityRuler: SKILL / TOOL / JOB_TITLE plus canonical `id` | Build | `skills.json` (vocab, aliases, demand %) |
| Noun chunks plus lemmas, giving skill candidates (with NLTK collocations) | Build | `candidates.json` |
| Lemma variant map | Build | `lemmas.json` (used by the browser) |
| (Stretch) spaCy on the résumé itself | Browser, only through custom Pyodide wheels | see 04 |

References: spaCy usage docs on rule-based matching / EntityRuler
(<https://spacy.io/usage/rule-based-matching#entityruler>), linguistic features (noun chunks,
lemmatization, NER) (<https://spacy.io/usage/linguistic-features>), and models
(<https://spacy.io/models/en>).
