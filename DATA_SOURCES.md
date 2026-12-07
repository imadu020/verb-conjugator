# Data sources & licences — Verb Conjugator

The conjugation tables on this site are **generated factual language data**,
built and verified with the pipeline in `tools/`. Nothing is scraped from a
commercial conjugator site.

## Sources

| Piece | Source | Licence / terms |
|---|---|---|
| Conjugation engine + datasets | **verbecc 2.1.0** (Python package) | LGPL-3.0 |
| French dataset lineage | **Verbiste** (data files verbecc builds on) | GPL/LGPL family — see verbecc's own notices |
| Cross-check engine | **mlconjug3 3.11.0** | MIT |
| Verb frequency ranking | OpenSubtitles frequency lists via **FrequencyWords** (hermitdave) | Open data (OpenSubtitles) |
| English glosses | Written for this project (500 per language) | Project content |
| Tense explainers | Written for this project, natively per language | Project content |

The shipped site contains generated tables (facts about how verbs conjugate),
not copies of the upstream datasets.

## Verification (see `tests/`)

- `tests/golden_check.py` — 118 hand-encoded reference forms for the most
  searched irregular verbs (ES ser/ir/tener/estar/haber, FR être/avoir/aller/
  faire, PT ser/ir/ter/estar/fazer) plus regular anchors: **118/118 pass**.
- `tools/crosscheck.py` vs mlconjug3 — 80,235 cells compared, **99.90%
  agreement** (`tests/crosscheck_report.txt`). Every remaining difference was
  reviewed: mlconjug3 junk cells (e.g. participle "paso" for pasar),
  pre-Acordo spellings on the mlconjug3 side (vêem/lêem/crêem/dêem), and the
  documented corrections below.
- Web spot-check: the Portuguese verb **ir** matches the published reference
  table at conjugacao.com.br exactly (including vós ides and the subjunctive
  future fores/fordes) — both Python engines were wrong there; the override
  below is what the site ships.

## Documented corrections applied in `tools/extract_data.py`

- ES **haber** present 3sg: dataset's impersonal "hay" replaced by the
  personal paradigm form "ha" (the page is the verb's personal conjugation).
- ES **valer** imperative tú: "val" → "vale" (plus full override list).
- PT **ir** present: vou/vais/vai/vamos/**ides**/vão (engines had an EP
  artefact "is" and wrong subjunctive forms; verified against reference).
- PT **doer** present eu: "doo" (engine produced truncated "do").
- PT **voar** present eu: "voo" (engine produced garbage "vor)").
- PT -ar verbs, nós present & preterite: rebuilt as stem+"amos" — the engine
  emitted European "falámos", truncated stems ("pens", "volt") and garbage
  cells ("bus)", "mBr)"). Exceptions dar→demos, estar→estivemos untouched.
- PT post-Acordo Ortográfico: vêem→veem, lêem→leem, crêem→creem, dêem→deem.
- ES **pasar / resultar / suceder**: verbecc 2.1.0 crashes on these (known
  upstream IndexError); the regular paradigm is used and cross-checked.
- Excluded on purpose: vulgar verbs (ES follar/joder/cagar/mear, FR
  foutre/baiser/sucer/chier/pisser/péter, PT foder/cagar/mijar) and French
  impersonal weather verbs (falloir/pleuvoir/neiger), which have no full
  six-person paradigm.

## Conventions

- Spanish: full tú/vosotros paradigm; no voseo.
- Portuguese: post-Acordo spelling; six persons (tu/vós included).
- French: traditional spelling; auxiliary (avoir/être) shown per verb.
- "Irregular" highlighting = a form differs from the regular paradigm of its
  own ending group (`tools/paradigms.py`, mirrored in `assets/js/regular.js`).
