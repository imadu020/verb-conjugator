# Verb Conjugator — SEO / query pass, 11 Dec 2026

Live: https://verb-conjugator.pages.dev · Branch `main` · Follows REVIEW_11DEC.md
(masterpiece pass same day). Agent-claimed, awaiting Imad's rendered-eye verdict.
Rank #1 is the aim, never promised. GSC/Bing submission: PARKED (verification
metas present; submission state not visible from repo/VM — owner session needed).

## Audit first (all 1,539 HTML files, scripted)
Already clean from the masterpiece pass: every title ≤60 chars, every
description 140–160, zero duplicate titles/descriptions, canonical + OG +
Twitter card on every indexable page, exactly one H1 per page, lang/viewport
set, no missing img alt, zero broken internal links (percent-encoded verb
URLs decoded before checking), sitemap exact (1,538 URLs = 1,538 indexable
pages; 404 excluded), robots.txt correct with sitemap line.
Gaps found: 27 indexable pages with no JSON-LD (about, privacy, 3 A–Z hubs,
23 tense explainers); visible FAQs on root/language homes/quizzes with no
FAQPage schema; verb pages never linked the tense guides; no English query
layer on the language hubs (English learners search "Spanish verb
conjugator", "ser conjugation chart", "how to conjugate être"); no sitemap
lastmod; hreflang only on root + language homes; no cache/security headers.

## Fixes shipped (build.py regenerated, no hand-edited HTML)
1. JSON-LD on every indexable page: explainers get LearningResource +
   BreadcrumbList; A–Z hubs CollectionPage + BreadcrumbList; about/privacy
   WebPage + BreadcrumbList. Re-audit: zero issues across 1,539 pages.
2. FAQPage schema wherever a FAQ is visibly rendered (root, 3 language
   homes, 3 quizzes) — schema matches on-page text exactly.
3. Internal linking: every verb page now links all its language's tense
   guides (7–8 cards); A–Z hubs link guides + quiz; explainers link quiz +
   A–Z. No doorway/thin pages created; hubs/guides deepened only.
4. English query layer: each language home gains a genuine "Spanish/French/
   Portuguese verb conjugator — for English speakers" section (how form
   search works, real present paradigm of ser/être/ser computed from the
   dataset, quiz link). Root FAQ gains "How do I conjugate a Spanish,
   French or Portuguese verb?". Native titles/H1s kept — they match native
   queries ("conjugación de ser") exactly; English gloss already in every
   verb description.
5. hreflang es/fr/pt/x-default added where true equivalents exist: A–Z
   hubs, quizzes, mastery pages. Verb/explainer pages have no 1:1
   equivalents, so none claimed.
6. Sitemap: `<lastmod>2026-12-11</lastmod>` on all 1,538 URLs (every page
   genuinely regenerated in this pass). og:locale per language,
   og:image width/height/alt (1200×630 verified), DefinedTerm inLanguage,
   WebSite inLanguage list.
7. `_headers`: /assets/* cache 1 day; nosniff + referrer-policy sitewide.
   Speed otherwise already lean (19 KB CSS, deferred JS, search index
   lazy-loaded, fonts display=swap + preconnect).

## YOUR OWN RESULT evidence
- Exhaustive audit re-run: 453,540 rule checks, 0 failures; golden 118/118;
  regular 897 cells 0 mismatches; quiz 180 questions 0 failures; Leitner 0;
  form-search index 69,512 forms verified dataset↔index, 0 failures.
- Independent spot recomputation against rendered pages, 47/47 exact:
  ES hablar regular -ar present/preterite/participle; ser suppletive
  present/preterite/subjunctive/imperative; FR être present/future/
  subjunctive, aller passé composé être-agreement (allé/allés);
  PT ser present/preterite/subjunctive, falar personal infinitive
  (falares/falarmos/falardes/falarem).
- Stranger test from rendered HTML (no live browser in this lane): root →
  language → search infinitive or conjugated form → full table; mobile
  rules from masterpiece pass unchanged (≥44px targets, 16px inputs).

## Ads / halal / honesty
Ad slots exactly as-is: page-top + page-bottom placeholders, empty,
self-removing; no Adsterra keys exist for this site, none invented; no
Popunder/Social Bar (ads.js states this; only commented PASTE_ placeholders).
Halal clean: language reference only. Counts recomputed, not copied:
1,500 verbs, 168,496 cells, 1,538 indexable pages.

## Top how-to queries targeted
1. "how to conjugate ser in Spanish" / "ser conjugation chart"
2. "Spanish verb conjugator" (search by form: "fui", "tengo")
3. "être conjugation" / "how to conjugate French verbs"
4. "Portuguese verb conjugator" / "ser conjugation Portuguese"
5. Native: "conjugación de [verbo]", "conjugaison de [verbe]",
   "conjugação de [verbo]" + tense guides ("presente de subjuntivo",
   "passé composé", "infinitivo pessoal")

## Deferred / parked
- GSC + Bing sitemap submission from owner session (IndexNow itself
  succeeded this pass: one batch of all 1,538 changed URLs, HTTP 200 —
  the masterpiece pass had seen 403 from this VM; key file verified live).
  GA4 property still absent (no tag invented).
- Adsterra registration + own keys (owner console chain).
- Example sentences and >500 verbs/language: need verified data, not padding.
- English per-verb titles: deliberately not churned; revisit only with
  real GSC query data showing English-query impressions.
