# Verb Conjugator

Full conjugation tables for 500 of the most-used verbs in **Spanish, French and
Portuguese** — every mood and tense on one page, irregular forms highlighted —
plus native tense explainers and a client-side regular-pattern conjugator for
any other verb.

- Brand colour: **#006064** (deep teal) on pure white.
- Live URL (once deployed): https://verb-conjugator.pages.dev
- Pure static site: run `python3 build.py`, serve the repo root.

## Layout

- `build.py` — generator (fleet pattern): root home, per-language homes,
  1,500 verb pages, A–Z indexes, 23 tense explainers, about/privacy/404,
  sitemap, robots.
- `data/verbs_{es,fr,pt}.json` — frozen, verified conjugation dataset
  (500 verbs per language). `data/glosses.py` — hand-written English meanings.
- `data_explainers.py` — tense explainer content, written natively per language.
- `tools/extract_data.py` — dataset builder (verbecc) with documented
  corrections. `tools/paradigms.py` — regular paradigms (irregular
  highlighting + reference for the JS conjugator). `tools/crosscheck.py` —
  independent-engine verification. `tools/submit_indexnow.py` — IndexNow.
- `tests/golden_check.py` — 118 hand-verified reference forms (all pass).
- `assets/js/regular.js` — the regular-pattern conjugator (mirrors
  paradigms.py; tested against the dataset in `tests/regular.test.mjs`).
- Form search (deconjugation): the language-home search also matches any
  conjugated form (`fui`, `suis`, `fiz`) and shows its tense/person;
  index completeness is exhaustively tested in `tests/search.test.mjs`.
- `tests/audit_11dec.py` — exhaustive rule verification of every
  rule-determined cell (453,540 checks). See `REVIEW_11DEC.md`.
- Quiz / tutor mode — `/{es,fr,pt}/quiz/` pages + `assets/js/quiz.js`:
  drills generated only from the site's own tables (build.py emits
  `/{lang}/quiz-data.json` from the same dataset records; present indicative
  + one past tense, regular-only or all verbs, `?verb=` deep-link from every
  verb page). Score/streak persist in localStorage only. Tested in
  `tests/quiz.test.mjs` (generated answers asserted equal to table cells).

## Data & licences

See `DATA_SOURCES.md`. Short version: tables generated with verbecc
(LGPL-3.0, French data from Verbiste), cross-checked with mlconjug3 (MIT),
verbs ranked by OpenSubtitles frequency.

## Rebuild the dataset

```bash
python3 -m venv venv && venv/bin/pip install "verbecc==2.1.0"
venv/bin/python tools/extract_data.py
venv/bin/python tests/golden_check.py
venv/bin/python tools/crosscheck.py   # needs mlconjug3 + scikit-learn 1.5.2
python3 build.py
```
