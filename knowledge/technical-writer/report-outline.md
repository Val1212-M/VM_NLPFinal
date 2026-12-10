# Report and README outline

Sources:
- Diátaxis documentation framework: https://diataxis.fr/
- Google developer documentation style guide: https://developers.google.com/style
- NLTK book (for citing methods): https://www.nltk.org/book/
- spaCy usage docs: https://spacy.io/usage

## Final report (NLP course)
1. **Problem:** match résumés to in-demand job skills, privately.
2. **Data:** postings sample, sources and licenses, size; taxonomy seed (data_jobs).
3. **Method:**
   - NLTK: tokenization (skill-aware regex), stopwords, MWETokenizer, FreqDist, collocations (likelihood ratio)
   - spaCy: en_core_web_sm, EntityRuler (SKILL ids), NER (ORG/GPE), noun chunks, lemmatizer
   - Why both: discovery agreement (collocations ∩ noun chunks), plus the runtime split (spaCy at build
     time, NLTK in the browser)
4. **Architecture:** diagram build → JSON → static site → Pyodide worker. Privacy guarantee and how
   it's tested.
5. **Evaluation:** P/R/F1 table (NLTK-only vs spaCy-only vs combined), error analysis.
6. **Limitations and future work.**
7. **References:** every link used.

## README (Diátaxis: tutorial plus reference)
Live link · what it does · privacy statement · run locally (`pip install -r requirements.txt`,
`python scripts/build_index.py`, `python -m http.server -d site`) · project structure · credits and licenses.

## Style
Short sentences, active voice, present tense, second person for instructions. Use code formatting
for file names and commands.
