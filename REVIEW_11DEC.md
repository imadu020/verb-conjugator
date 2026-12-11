# Verb Conjugator — deep review & six-axis build, 11 Dec 2026

Live: https://verb-conjugator.pages.dev · Branch: `main` · Brand #006064 on white.
Languages established from code/data: **Spanish, French, Portuguese** only.

## Phase 1 — inventory (recomputed from data, not copy)

| Lang | Verbs | Tense/mood keys | Cells | Irregular-flagged cells* |
|---|---|---|---|---|
| ES | 500 | 25 (20 finite + 5 non-finite) | 61,500 | — |
| FR | 500 | 21 (16 finite + 5 non-finite) | 48,996 | — |
| PT | 500 | 23 (18 finite + 5 non-finite) | 58,000 | — |
| **Total** | **1,500** | | **168,496** | |

1,538 sitemap URLs = 1,538 indexable pages (exact, verified); 1,539 HTML
files incl. 404. 23 tense explainers (ES 7, FR 8, PT 8), quiz + Leitner
mastery per language, regular-pattern conjugator, device-voice speak.
Regular-flag verbs: ES 300, FR 314, PT 324. Zero broken internal links;
all JSON-LD parses.

## YOUR OWN RESULT — exhaustive verification (`tests/audit_11dec.py`, new)

453,540 rule checks, **0 failures** after fixes. Every rule-determined cell
verified, not sampled: compound tenses = auxiliary paradigm (from the
auxiliary's own record; FR être plural participle agreement) + participle
for all 1,500 verbs; ES/PT imperfect & future subjunctive and PT
mais-que-perfeito from the 3pl preterite stem (incl. PT nós/vós accent
rules, thematic -er ê vs irregular-stem é, sair-type í handling);
conditionals from future stems (ES/FR/PT); imperatives derived from
present/subjunctive; FR imparfait from nous-present stem (incl. -ger/-cer
spelling); every regular-flag verb cell equals the regular model; every
irregular flag recomputed cell-by-cell. Plus existing golden check
118/118 and a manual present/preterite/participle check of ~55 top
irregulars across the three languages (decir…caer, devoir…pouvoir,
dizer…valer) — all matched standard references. Prior cross-engine check
(verbecc vs mlconjug3, 99.90% of 80,235 cells) stands in DATA_SOURCES.md.

### Defects found & fixed
1. **FR pouvoir imperative rendered "None" twice** — defective verb has no
   imperative; cards now explain that in French. Only null cells in data.
2. **322 wrong irregular flags**: 14 FR être-auxiliary verbs (aller,
   partir, passer, sortir, rester, arriver, tomber, rentrer, entrer,
   retourner, monter, descendre, remonter, repartir) had plural compound
   forms flagged irregular although they follow the regular être pattern
   with participle agreement. Flags recomputed aux-aware in
   `data/verbs_fr.json`; highlighting and irregular counts now truthful.
3. **SEO**: 243 titles >60 chars and 449 descriptions outside 140–160
   (explainer descriptions were truncated mid-word at 155). All 1,539
   pages now title ≤60, description 140–160; verb descriptions include
   the present 3sg form; explainer descriptions are whole sentences /
   clause-boundary cuts.
4. **Truth**: "the 500 most-used verbs" → "500 of the most-used verbs"
   (vulgar/impersonal exclusions mean it is not a strict top-500);
   root description no longer implies any verb conjugates fully
   (regular-pattern tool is labelled as such everywhere it appears).
5. FR badge said English "Regular/Irregular" → "Régulier/Irrégulier"
   (page + FAQ).
6. FR elision: answer strip/FAQ/speak line wrote "je ai pu" / "je aime";
   now j'ai / j'aime / j'habite, with h aspiré preserved (je hurle).
7. Empty ad slots removed after 4.5 s (layout shift) → removed at once.

## Competitor analysis (ideas only)
SpanishDict / Reverso / Le Conjugueur / Verbix class: wider verb counts,
example sentences, audio, and — the gap closed here — **search by any
conjugated form** (deconjugation). Verb count (500/language) and example
sentences remain competitor advantages; both need new verified data and
are deferred rather than padded. Already present and kept: quiz/Leitner,
mastery map, explainers, irregular highlighting, device-voice audio.

## Phase 2 — six-axis build
- **Interface**: existing winner-craft teal field kept; gentle one-shot
  rise animation on hero/cards, `prefers-reduced-motion` respected.
- **Working**: defects above fixed; **form search shipped** — typing
  `fui`, `suis`, `fiz`, `allés`, `fazermos` finds the verb with the
  matched form, tense and person shown. Index completeness exhaustive:
  69,512 simple forms verified dataset↔index (`tests/search.test.mjs`).
  Index lazy-loads on focus, tense keys shipped once (519–668 KB/lang).
- **Mobile**: nav/brand/search results/verb grid/speak button ≥44 px;
  inputs already ≥16 px (1.15 rem); tighter 16 px gutters ≤640 px;
  answer grid 2-col; no horizontal overflow (tense grid 1-col ≤640 px).
- **SEO**: titles/descriptions fitted fleet-wide (above); hreflang
  es/fr/pt/x-default on root + language homes; BreadcrumbList schema on
  verb pages; sitemap exact; IndexNow key file live and correct; submission attempted post-deploy, api.indexnow.org returned 403 from this VM — retry from owner session.
- **Ads**: no Adsterra keys for this site exist in the 9 Dec inventory —
  none invented. Standard slots (page-top after tables, page-bottom
  footer) remain, empty slots self-remove; no Popunder/Social Bar;
  Smartlink only when a genuine key exists (no download on this site,
  so a footer "Sponsored" link is the only honest placement).
- **Halal**: clean — language reference, vulgar verbs already excluded.

## Tests (all pass)
`golden_check.py` 118/118 · `audit_11dec.py` 453,540 checks 0 failures ·
`regular.test.mjs` 897 cells 0 mismatches · `quiz.test.mjs` 180 questions
0 failures · `leitner.test.mjs` 0 failures · `search.test.mjs` 0 failures.

## Deferred / owed
- Adsterra registration + own keys (owner console chain); GA4 property
  (no tag in build.py); GSC/Bing sitemap submission state unknown from
  repo (verification metas present).
- Verb library beyond 500/language and example sentences: need verified
  data sources, not padding.
- FR pouvoir feminine participle "pue" ships from dataset (participle is
  invariable in use); left as dataset records it.
- Owner rendered-eye verdict owed (PC + mobile stranger test done from
  code/rendered HTML, not a live browser in this lane).
