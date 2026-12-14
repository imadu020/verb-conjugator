#!/usr/bin/env python3
"""Verb Conjugator — static site generator (fleet pattern).
Data: data/verbs_{es,fr,pt}.json (500 verbs per language, verified tables),
data/glosses.py (hand-written English meanings), data_explainers.py.
Output: plain static HTML, hostable anywhere (Cloudflare Pages)."""
import html
import importlib.util
import json
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://verb-conjugator.pages.dev"
BRAND = "Verb Conjugator"
OG_LOCALE = {"en": "en_US", "es": "es_ES", "fr": "fr_FR", "pt": "pt_PT"}
LASTMOD = "2026-12-11"  # every page regenerated with the 11 Dec SEO pass
sys.path.insert(0, os.path.join(ROOT, "tools"))
import paradigms  # noqa: E402
import data_explainers  # noqa: E402


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GLOSSES = _load(os.path.join(ROOT, "data", "glosses.py"), "glosses").GLOSSES

GSC_META = '<meta name="google-site-verification" content="uQ9xg8imZjGIWRIGJfR53kr6HFTTFuTXsKVx3HOzB7U">\n<meta name="google-site-verification" content="4cG-Xgdo_r61ClE7yeh8MrbAPYSqcxFUXi9z2Y-alfo">'
BING_META = '<meta name="msvalidate.01" content="E5F879FBB833435C6F9525BAB29B8A7B">'

LANGS = {
    "es": dict(
        name="Spanish", native="Español", dir_word="verbos", tense_dir="tiempos",
        persons=["yo", "tú", "él · ella · usted", "nosotros", "vosotros", "ellos · ellas · ustedes"],
        imp_persons=["tú", "usted", "nosotros", "vosotros", "ustedes"],
        moods=[("indicativo", "Indicativo"), ("subjuntivo", "Subjuntivo"),
               ("condicional", "Condicional"), ("imperativo", "Imperativo")],
        tense_order={
            "indicativo": ["presente", "imperfecto", "preterito", "futuro", "perfecto",
                           "pluscuamperfecto", "futuro_perfecto", "anterior"],
            "subjuntivo": ["presente", "imperfecto_ra", "imperfecto_se", "futuro", "perfecto",
                           "pluscuamperfecto_ra", "pluscuamperfecto_se", "futuro_perfecto"],
            "condicional": ["simple", "perfecto"],
            "imperativo": ["afirmativo", "negativo"],
        },
        tense_labels={
            "indicativo|presente": ("Presente", "Present"), "indicativo|imperfecto": ("Pretérito imperfecto", "Imperfect"),
            "indicativo|preterito": ("Pretérito perfecto simple", "Preterite"), "indicativo|futuro": ("Futuro simple", "Future"),
            "indicativo|perfecto": ("Pretérito perfecto", "Present perfect"), "indicativo|pluscuamperfecto": ("Pretérito pluscuamperfecto", "Past perfect"),
            "indicativo|futuro_perfecto": ("Futuro perfecto", "Future perfect"), "indicativo|anterior": ("Pretérito anterior", "Past anterior"),
            "subjuntivo|presente": ("Presente", "Present"), "subjuntivo|imperfecto_ra": ("Imperfecto (-ra)", "Imperfect -ra"),
            "subjuntivo|imperfecto_se": ("Imperfecto (-se)", "Imperfect -se"), "subjuntivo|futuro": ("Futuro simple", "Future"),
            "subjuntivo|perfecto": ("Pretérito perfecto", "Perfect"), "subjuntivo|pluscuamperfecto_ra": ("Pluscuamperfecto (-ra)", "Pluperfect -ra"),
            "subjuntivo|pluscuamperfecto_se": ("Pluscuamperfecto (-se)", "Pluperfect -se"), "subjuntivo|futuro_perfecto": ("Futuro perfecto", "Future perfect"),
            "condicional|simple": ("Condicional simple", "Conditional"), "condicional|perfecto": ("Condicional perfecto", "Conditional perfect"),
            "imperativo|afirmativo": ("Afirmativo", "Affirmative commands"), "imperativo|negativo": ("Negativo", "Negative commands"),
            "nonfinite|infinitivo_pessoal": ("Infinitivo pessoal", "Personal infinitive"),
        },
        nonfinite=[("infinitivo", "Infinitivo"), ("infinitivo_compuesto", "Infinitivo compuesto"),
                   ("gerundio", "Gerundio"), ("gerundio_compuesto", "Gerundio compuesto"),
                   ("participio", "Participio")],
        strip=[("indicativo", "presente", "Presente · él/ella"), ("indicativo", "preterito", "Pretérito · él/ella"),
               ("subjuntivo", "presente", "Subjuntivo · él/ella")],
        tool_anchor="conjugador",
    ),
    "fr": dict(
        name="French", native="Français", dir_word="verbes", tense_dir="temps",
        persons=["je", "tu", "il · elle · on", "nous", "vous", "ils · elles"],
        imp_persons=["tu", "nous", "vous"],
        moods=[("indicatif", "Indicatif"), ("subjonctif", "Subjonctif"),
               ("conditionnel", "Conditionnel"), ("imperatif", "Impératif")],
        tense_order={
            "indicatif": ["present", "imparfait", "passe_simple", "futur", "passe_compose",
                          "plus_que_parfait", "passe_anterieur", "futur_anterieur"],
            "subjonctif": ["present", "imparfait", "passe", "plus_que_parfait"],
            "conditionnel": ["present", "passe"],
            "imperatif": ["present", "passe"],
        },
        tense_labels={
            "indicatif|present": ("Présent", "Present"), "indicatif|imparfait": ("Imparfait", "Imperfect"),
            "indicatif|passe_simple": ("Passé simple", "Literary past"), "indicatif|futur": ("Futur simple", "Future"),
            "indicatif|passe_compose": ("Passé composé", "Compound past"), "indicatif|plus_que_parfait": ("Plus-que-parfait", "Past perfect"),
            "indicatif|passe_anterieur": ("Passé antérieur", "Past anterior"), "indicatif|futur_anterieur": ("Futur antérieur", "Future perfect"),
            "subjonctif|present": ("Présent", "Present"), "subjonctif|imparfait": ("Imparfait", "Imperfect"),
            "subjonctif|passe": ("Passé", "Past"), "subjonctif|plus_que_parfait": ("Plus-que-parfait", "Pluperfect"),
            "conditionnel|present": ("Présent", "Present"), "conditionnel|passe": ("Passé", "Past"),
            "imperatif|present": ("Présent", "Present"), "imperatif|passe": ("Passé", "Past"),
        },
        nonfinite=[("infinitif", "Infinitif"), ("infinitif_passe", "Infinitif passé"),
                   ("participe_present", "Participe présent"), ("participe_passe", "Participe passé"),
                   ("gerondif", "Gérondif")],
        strip=[("indicatif", "present", "Présent · il/elle"), ("indicatif", "passe_compose", "Passé composé · il/elle"),
               ("subjonctif", "present", "Subjonctif · il/elle")],
        tool_anchor="conjugueur",
    ),
    "pt": dict(
        name="Portuguese", native="Português", dir_word="verbos", tense_dir="tempos",
        persons=["eu", "tu", "ele · ela · você", "nós", "vós", "eles · elas · vocês"],
        imp_persons=["tu", "você", "nós", "vós", "vocês"],
        moods=[("indicativo", "Indicativo"), ("subjuntivo", "Subjuntivo"),
               ("condicional", "Condicional"), ("imperativo", "Imperativo")],
        tense_order={
            "indicativo": ["presente", "imperfeito", "perfeito", "mais_que_perfeito", "futuro",
                           "perfeito_composto", "mq_perfeito_composto", "futuro_composto"],
            "subjuntivo": ["presente", "imperfeito", "futuro", "perfeito", "mais_que_perfeito", "futuro_composto"],
            "condicional": ["presente", "composto"],
            "imperativo": ["afirmativo", "negativo"],
        },
        tense_labels={
            "indicativo|presente": ("Presente", "Present"), "indicativo|imperfeito": ("Pretérito imperfeito", "Imperfect"),
            "indicativo|perfeito": ("Pretérito perfeito", "Simple past"), "indicativo|mais_que_perfeito": ("Pretérito mais-que-perfeito", "Pluperfect"),
            "indicativo|futuro": ("Futuro do presente", "Future"), "indicativo|perfeito_composto": ("Pretérito perfeito composto", "Present perfect comp."),
            "indicativo|mq_perfeito_composto": ("Mais-que-perfeito composto", "Pluperfect comp."), "indicativo|futuro_composto": ("Futuro composto", "Future perfect"),
            "subjuntivo|presente": ("Presente", "Present"), "subjuntivo|imperfeito": ("Pretérito imperfeito", "Imperfect"),
            "subjuntivo|futuro": ("Futuro", "Future"), "subjuntivo|perfeito": ("Pretérito perfeito", "Perfect"),
            "subjuntivo|mais_que_perfeito": ("Pretérito mais-que-perfeito", "Pluperfect"), "subjuntivo|futuro_composto": ("Futuro composto", "Future perfect"),
            "condicional|presente": ("Futuro do pretérito", "Conditional"), "condicional|composto": ("Futuro do pretérito composto", "Conditional perfect"),
            "imperativo|afirmativo": ("Afirmativo", "Affirmative commands"), "imperativo|negativo": ("Negativo", "Negative commands"),
            "nonfinite|infinitivo_pessoal": ("Infinitivo pessoal", "Personal infinitive"),
        },
        nonfinite=[("infinitivo", "Infinitivo"), ("infinitivo_compuesto", "Infinitivo composto"),
                   ("gerundio", "Gerúndio"), ("participio", "Particípio")],
        strip=[("indicativo", "presente", "Presente · ele/ela"), ("indicativo", "perfeito", "Pret. perfeito · ele/ela"),
               ("subjuntivo", "presente", "Subjuntivo · ele/ela")],
        tool_anchor="conjugador",
    ),
}

def _normalize(rec):
    """Dataset record {inf, forms{'mood|tense': …}, irr, group, aux?} →
    internal record {infinitive, tenses{(mood, tense): …}, _irr, group, aux}.
    Non-finite forms nest under ('nonfinite', '') like the page builders expect."""
    tenses = {}
    for k, v in rec["forms"].items():
        mood, tense = k.split("|", 1)
        if mood == "nonfinite":
            tenses.setdefault(("nonfinite", ""), {})[tense] = v
        else:
            tenses[(mood, tense)] = v
    irr = {}
    for k, v in rec["irr"].items():
        mood, tense = k.split("|", 1)
        if isinstance(v, list):
            s = {i for i, b in enumerate(v) if b}
            if s:
                irr[(mood, tense)] = s
        elif v:
            irr[(mood, tense)] = {-1}
    return {"infinitive": rec["inf"], "tenses": tenses, "_irr": irr,
            "group": rec.get("group"), "aux": rec.get("aux"),
            "regular": rec.get("regular", False)}


DATA = {}
for _lang in LANGS:
    with open(os.path.join(ROOT, "data", f"verbs_{_lang}.json"), encoding="utf-8") as fh:
        DATA[_lang] = [_normalize(r) for r in json.load(fh)["verbs"]]


def e(s):
    return html.escape(str(s), quote=True)


def q(path):
    return urllib.parse.quote(path, safe="/")


def url(lang, *parts):
    return "/" + "/".join([lang] + [str(p) for p in parts]) + "/"


def verb_url(lang, inf):
    return url(lang, inf)


# ---------------------------------------------------------------- irregulars
# Irregular flags ship precomputed in the dataset (extract_data.py compared
# every cell against tools/paradigms.py); build.py only reads them.
def irr_of(lang, rec):
    return rec["_irr"]


def irr_count(lang, rec):
    """Highlighted-form count for badge/FAQ text: finite moods + the PT
    personal infinitive (plain non-finite chips are not counted)."""
    return sum(len(v) for (mood, tense), v in rec["_irr"].items()
               if mood != "nonfinite" or tense == "infinitivo_pessoal")


# ---------------------------------------------------------------- chrome
def head(title, desc, path, lang_attr="en", extra_ld=None, og_title=None, alternates=None):
    canonical = BASE + q(path)
    alt_html = ""
    if alternates:
        alt_html = "\n".join(
            f'<link rel="alternate" hreflang="{hl}" href="{BASE}{q(p)}">'
            for hl, p in alternates) + "\n"
    ld = ""
    if extra_ld:
        ld = '<script type="application/ld+json">' + json.dumps(extra_ld, ensure_ascii=False) + "</script>"
    return f"""<!DOCTYPE html>
<html lang="{lang_attr}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
{alt_html}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{e(og_title or title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{BRAND} — Spanish, French and Portuguese conjugation tables">
<meta property="og:locale" content="{OG_LOCALE.get(lang_attr, 'en_US')}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css">
{GSC_META}
{BING_META}
{ld}
</head>
<body>
"""


def header(active=None):
    links = [("/", "Home"), ("/es/", "Español"), ("/fr/", "Français"), ("/pt/", "Português"),
             ("/about/", "About")]
    nav = "".join(
        f'<a href="{href}"{" class=\"on\"" if active == href else ""}>{label}</a>'
        for href, label in links)
    return f"""<header class="site-head"><div class="head-in">
<a class="brand" href="/"><img class="logo-mark" src="/logo.svg" alt="" width="30" height="30">Verb<span>Conjugator</span></a>
<nav>{nav}</nav></div></header>
"""


AD_SLOTS = """<div class="ad-slot" data-ad-slot="page-top"></div>"""
AD_BOTTOM = """<div class="ad-slot" data-ad-slot="page-bottom"></div>
<script src="/assets/js/ads.js" defer></script>"""

SISTERS = [
    ("https://word-solver-94j.pages.dev", "#33691E", "W", "Word Solver",
     "Unscramble letters, solve Wordles, win at Scrabble"),
    ("https://times-tables-world.pages.dev", "#00B0FF", "×", "Times Tables World",
     "Multiplication tables 1–20 in five languages"),
    ("https://nomes-brasil.pages.dev", "#009739", "N", "Nomes do Brasil",
     "Brazilian baby names, meanings and real rankings"),
    ("https://cooking-times-alh.pages.dev", "#0277BD", "C", "CookTimes",
     "Cooking times & safe temperatures for every food"),
]


def sisters_html():
    cards = "".join(
        f'<a class="sister-card" style="--sc:{c}" href="{u}"><span class="sister-mark">{m}</span>'
        f'<span class="sister-body"><strong>{n}</strong><span>{d}</span></span>'
        f'<span class="sister-go">Open →</span></a>'
        for u, c, m, n, d in SISTERS)
    return f"""<div class="sisters"><h2>More free tools from WebMint</h2>
<div class="sister-grid">{cards}</div></div>"""


def directory_html():
    groups = [
        ("Study &amp; Exams", [("ScholarPath", "https://web.scholarpath.workers.dev"),
                               ("Test Arena", "https://test-arena-1nz.pages.dev"),
                               ("Result Hub", "https://result-hub.pages.dev"),
                               ("Typing Test Hub", "https://typingtesthub.pages.dev"),
                               ("AniMint", "https://animint.pages.dev")]),
        ("Everyday Tools", [("PriceMyDeal", "https://pricemydeal.pages.dev"),
                            ("CookTimes", "https://cooking-times-alh.pages.dev"),
                            ("Word Solver", "https://word-solver-94j.pages.dev"),
                            ("Verb Conjugator", BASE),
                            ("Can Dogs Eat?", "https://can-dogs-eat.pages.dev"),
                            ("Times Tables World", "https://times-tables-world.pages.dev"),
                            ("Party Questions Hub", "https://party-questions.pages.dev"),
                            ("Crochet Library", "https://crochet-library.pages.dev")]),
        ("Create &amp; Media", [("Dreamland", "https://dreamlandhd.pages.dev"),
                                ("ClipMint", "https://clipmint-580.pages.dev"),
                                ("SubtitleFlow", "https://subtitleflow.pages.dev"),
                                ("CreatorFlow", "https://creatorflow.pages.dev")]),
        ("Names &amp; Life", [("Nomes do Brasil", "https://nomes-brasil.pages.dev"),
                              ("Mehndi Studio", "https://mehndi-studio-bh9.pages.dev")]),
        ("The Hub", [("WebMint — all tools in one place", "https://webmintpk.pages.dev")]),
    ]
    out = []
    for gname, items in groups:
        lis = "".join(f'<li><a href="{u}">{n}</a></li>' for n, u in items)
        out.append(f'<div class="fleet-group"><h3>{gname}</h3><ul>{lis}</ul></div>')
    return ('<div class="fleet-dir"><h2>Explore the WebMint family</h2>'
            f'<div class="fleet-grid">{"".join(out)}</div></div>')


def footer(note):
    return f"""{sisters_html()}
<footer class="site-foot"><div class="site-foot-in">
<p class="foot-note">{note}</p>
<p class="foot-note"><a href="/about/">About &amp; data sources</a> · <a href="/privacy/">Privacy</a> ·
<a href="/es/">Español</a> · <a href="/fr/">Français</a> · <a href="/pt/">Português</a></p>
</div>{directory_html()}</footer>
{AD_BOTTOM}
</body>
</html>"""


def faq_html(pairs):
    items = "".join(f"<h3>{e(qq)}</h3><p>{aa}</p>" for qq, aa in pairs)
    return f'<section class="faq"><h2>Frequently asked questions</h2>{items}</section>'


def faq_ld(pairs):
    return {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": qq,
                        "acceptedAnswer": {"@type": "Answer", "text": html.unescape(aa)}}
                       for qq, aa in pairs],
    }



def breadcrumb_ld(lang, name, path):
    items = [{"@type": "ListItem", "position": 1, "name": "Verb Conjugator", "item": BASE + "/"}]
    if lang:
        items.append({"@type": "ListItem", "position": 2, "name": LANGS[lang]["native"],
                      "item": BASE + f"/{lang}/"})
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": name,
                  "item": BASE + q(path)})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def webpage_ld(name, desc, path, lang_attr="en", typ="WebPage"):
    return {"@context": "https://schema.org", "@type": typ, "name": name,
            "description": desc, "url": BASE + q(path), "inLanguage": lang_attr}


def pronoun_form(lang, person, form):
    """Pronoun + form as written French/Spanish/Portuguese: FR je elides
    before a vowel (j'ai, j'aime) and h muet (j'habite), never before
    h aspire (je hurle). Other languages/persons join with a space."""
    if lang == "fr" and person == "je" and form:
        if form[0].lower() in "aeiouyàâéèêëîïôöùûü" or form.startswith(("habill", "habitu", "habit")):
            return "j'" + form
    return f"{person} {form}"

# ---------------------------------------------------------------- tables
def tense_card(lang, rec, mood, tense, irr):
    L = LANGS[lang]
    if (mood, tense) == ("nonfinite", "infinitivo_pessoal"):
        forms = rec["tenses"][("nonfinite", "")]["infinitivo_pessoal"]
    else:
        forms = rec["tenses"][(mood, tense)]
    native, en = L["tense_labels"].get(f"{mood}|{tense}", (tense, ""))
    persons = L["imp_persons"] if mood in ("imperativo", "imperatif") else L["persons"]
    if lang == "pt" and (mood, tense) == ("nonfinite", "infinitivo_pessoal"):
        persons = L["persons"]
    diff = irr.get((mood, tense), set())
    rows = ""
    if forms is None:
        note = {"fr": "Pas d'impératif : ce verbe défectif ne s'emploie pas à l'impératif.",
                "es": "Sin imperativo para este verbo.",
                "pt": "Sem imperativo para este verbo."}[lang]
        rows = f'<tr><td>{e(note)}</td></tr>'
    elif isinstance(forms, list):
        for i, f in enumerate(forms):
            cls = ' class="irr"' if i in diff else ""
            dot = ' <span class="irr-dot" aria-hidden="true">●</span>' if i in diff else ""
            rows += f"<tr><th>{e(persons[i])}</th><td{cls}>{e(f)}{dot}</td></tr>"
    else:
        rows = f"<tr><td>{e(forms)}</td></tr>"
    return (f'<div class="tense-card"><h3>{e(native)}<span class="en">{e(en)}</span></h3>'
            f'<table class="conj">{rows}</table></div>')


# ---------------------------------------------------------------- verb page
def verb_page(lang, rec):
    L = LANGS[lang]
    inf = rec["infinitive"]
    gloss = GLOSSES[lang][inf]
    irr = irr_of(lang, rec)
    n_irr = irr_count(lang, rec)
    path = verb_url(lang, inf)

    pres3 = rec["tenses"][(L["moods"][0][0], "presente" if lang != "fr" else "present")][2]
    title_variants = {
        "es": [f"Conjugación de {inf} — todos los tiempos | {BRAND}",
               f"Conjugación de {inf} | {BRAND}"],
        "fr": [f"Conjugaison de {inf} — tous les temps | {BRAND}",
               f"Conjugaison de {inf} | {BRAND}"],
        "pt": [f"Conjugação de {inf} — todos os tempos | {BRAND}",
               f"Conjugação de {inf} | {BRAND}"],
    }[lang]
    title = next((t for t in title_variants if len(t) <= 60), title_variants[-1])
    desc_variants = {
        "es": [f"Conjugación de {inf} ({gloss}): presente «{pres3}», pretérito, subjuntivo e imperativo. Todos los tiempos en una página, irregulares marcados en rojo.",
               f"Conjugación completa de {inf}: presente «{pres3}», pretérito, imperfecto, futuro, subjuntivo e imperativo, con las formas irregulares marcadas en rojo.",
               f"Conjugación de {inf} en todos los tiempos: presente «{pres3}», pretérito, subjuntivo e imperativo. Formas irregulares marcadas en rojo. Gratis, sin registro.",
               f"Conjugación de {inf}: presente «{pres3}» y todos los tiempos y modos en una página, con las formas irregulares marcadas en rojo. Gratis y sin registro.",
               f"Conjugación de {inf}: presente «{pres3}», pretérito, subjuntivo e imperativo, y todos los demás tiempos en una página. Irregulares en rojo."],
        "fr": [f"Conjugaison de {inf} ({gloss}) : présent « {pres3} », passé composé, subjonctif et impératif. Tous les temps sur une page, irréguliers signalés en rouge.",
               f"Conjugaison complète de {inf} : présent « {pres3} », passé composé, imparfait, futur, subjonctif et impératif, formes irrégulières signalées en rouge.",
               f"Conjugaison de {inf} à tous les temps : présent « {pres3} », passé composé, subjonctif et impératif. Irréguliers signalés en rouge. Gratuit, sans inscription.",
               f"Conjugaison de {inf} : présent « {pres3} » et tous les temps et modes sur une page, formes irrégulières signalées en rouge. Gratuit, sans inscription.",
               f"Conjugaison de {inf} : présent « {pres3} », passé composé, subjonctif, impératif et tous les autres temps sur une page. Irréguliers en rouge."],
        "pt": [f"Conjugação de {inf} ({gloss}): presente «{pres3}», pretérito, subjuntivo e imperativo. Todos os tempos numa página, irregulares marcados a vermelho.",
               f"Conjugação completa de {inf}: presente «{pres3}», pretérito perfeito, imperfeito, futuro, subjuntivo e imperativo, formas irregulares a vermelho.",
               f"Conjugação de {inf} em todos os tempos: presente «{pres3}», pretérito, subjuntivo e imperativo. Irregulares marcados a vermelho. Grátis, sem registo.",
               f"Conjugação de {inf}: presente «{pres3}» e todos os tempos e modos numa página, com as formas irregulares marcadas a vermelho. Grátis e sem registo.",
               f"Conjugação de {inf}: presente «{pres3}», pretérito, subjuntivo e imperativo, e todos os outros tempos numa página. Irregulares a vermelho."],
    }[lang]
    desc = next((d for d in desc_variants if 140 <= len(d) <= 160),
                min(desc_variants, key=lambda d: abs(len(d) - 150)))

    # answer strip
    cells = []
    for mood, tense, label in L["strip"]:
        forms = rec["tenses"][(mood, tense)]
        cells.append(
            f'<div class="answer-cell"><span class="answer-label">{e(label)}</span>'
            f'<span class="answer-big">{e(forms[2])}</span>'
            f'<span class="answer-sub">{e(pronoun_form(lang, L["persons"][0], forms[0]))} · '
            f'{e(pronoun_form(lang, L["persons"][3], forms[3]))}</span></div>')
    strip = f'<div class="answer-grid">{"".join(cells)}</div>'

    # non-finite chips
    nf = rec["tenses"].get(("nonfinite", ""), {})
    chips = []
    for key, label in L["nonfinite"]:
        if key not in nf:
            continue
        val = nf[key]
        if isinstance(val, list):  # FR participe passé: 4 forms
            val = " · ".join(val)
        chips.append(f'<span class="chip">{e(label)}: <strong>{e(val)}</strong></span>')
    if lang == "fr":
        aux_txt = {"es": "", "fr": "", "pt": ""}  # placeholder
        aux_note = ("Auxiliaire au passé composé : <strong>être</strong> — le participe s'accorde avec le sujet."
                    if rec.get("aux") == "être" else
                    "Auxiliaire au passé composé : <strong>avoir</strong>.")
        chips.append(f'<span class="chip">{aux_note}</span>')
    chips_html = f'<div class="chips">{"".join(chips)}</div>'

    if n_irr == 0:
        badge = '<span class="badge">' + {"es": "Regular", "fr": "Régulier", "pt": "Regular"}[lang] + '</span>'
        reg_txt = {"es": "Este verbo es completamente regular: sigue el patrón de su terminación en todos los tiempos.",
                   "fr": "Ce verbe est entièrement régulier : il suit le modèle de sa terminaison à tous les temps.",
                   "pt": "Este verbo é totalmente regular: segue o padrão da sua terminação em todos os tempos."}[lang]
    else:
        badge = '<span class="badge irr">' + {"es": "Irregular", "fr": "Irrégulier", "pt": "Irregular"}[lang] + '</span>'
        reg_txt = {"es": f"Este verbo tiene {n_irr} formas que se salen del patrón regular, marcadas en rojo con ●.",
                   "fr": f"Ce verbe compte {n_irr} formes qui s'écartent du modèle régulier, signalées en rouge par ●.",
                   "pt": f"Este verbo tem {n_irr} formas fora do padrão regular, marcadas a vermelho com ●."}[lang]

    meaning = {"es": f"Significado en inglés: <strong>{e(gloss)}</strong>.",
               "fr": f"En anglais : « <strong>{e(gloss)}</strong> ».",
               "pt": f"Significado em inglês: <strong>{e(gloss)}</strong>."}[lang]

    extra_note = ""
    if lang == "es" and inf == "coger":
        extra_note = ('<p class="small">Nota de uso: en gran parte de América Latina «coger» tiene un '
                      'sentido vulgar; allí se prefiere «tomar» o «agarrar». En España es un verbo '
                      'corriente y neutro.</p>')

    sections = []
    for mood, mood_label in L["moods"]:
        cards = "".join(tense_card(lang, rec, mood, t, irr) for t in L["tense_order"][mood]
                        if (mood, t) in rec["tenses"])
        sections.append(f'<h2 class="mood-title">{e(mood_label)}</h2><div class="tense-grid">{cards}</div>')
    if lang == "pt" and "infinitivo_pessoal" in rec["tenses"].get(("nonfinite", ""), {}):
        card = tense_card(lang, rec, "nonfinite", "infinitivo_pessoal", irr)
        sections.append('<h2 class="mood-title">Infinitivo pessoal</h2>'
                        f'<div class="tense-grid">{card}</div>'
                        '<p class="small">O infinitivo pessoal é exclusivo do português: '
                        'conjuga-se por pessoas. <a href="/pt/tempos/infinitivo-pessoal/">Como e quando usá-lo</a>.</p>')

    pres = rec["tenses"][(L["moods"][0][0], "presente" if lang != "fr" else "present")]
    pres_line = ", ".join(pronoun_form(lang, L["persons"][i], pres[i]) for i in range(6))
    part_key = {"es": "participio", "fr": "participe_passe", "pt": "participio"}[lang]
    part_val = nf[part_key]
    if isinstance(part_val, list):
        part_val = part_val[0]
    if lang == "es":
        pairs = [
            (f"¿Cómo se conjuga {inf} en presente de indicativo?", f"{pres_line}."),
            (f"¿Cuál es el participio de {inf}?", f"El participio de {inf} es «{part_val}»: se usa con haber para formar los tiempos perfectos (he {part_val}, había {part_val}…)."),
            (f"¿El verbo {inf} es regular o irregular?",
             "Es completamente regular: sigue el patrón de su terminación en todos los tiempos." if n_irr == 0
             else f"Es irregular: tiene {n_irr} formas que se salen del patrón regular, marcadas en rojo en las tablas de esta página."),
        ]
        h1 = f"Conjugación de <span>{e(inf)}</span>"
    elif lang == "fr":
        pairs = [
            (f"Comment conjuguer {inf} au présent ?", f"{pres_line}."),
            (f"Quel est le participe passé de {inf} ?", f"Le participe passé de {inf} est « {part_val} » : il forme les temps composés avec {'être' if rec.get('aux') == 'être' else 'avoir'} (par exemple au passé composé)."),
            (f"Le verbe {inf} est-il régulier ?",
             "Oui, entièrement : il suit le modèle régulier de sa terminaison à tous les temps." if n_irr == 0
             else f"Non : {n_irr} de ses formes s'écartent du modèle régulier ; elles sont signalées en rouge dans les tableaux de cette page."),
        ]
        h1 = f"Conjugaison de <span>{e(inf)}</span>"
    else:
        pairs = [
            (f"Como conjugar {inf} no presente do indicativo?", f"{pres_line}."),
            (f"Qual é o particípio de {inf}?", f"O particípio de {inf} é «{part_val}»: usa-se com ter/haver para formar os tempos compostos (tenho {part_val}, tinha {part_val}…)."),
            (f"O verbo {inf} é regular ou irregular?",
             "É totalmente regular: segue o padrão da sua terminação em todos os tempos." if n_irr == 0
             else f"É irregular: tem {n_irr} formas fora do padrão regular, marcadas a vermelho nas tabelas desta página."),
        ]
        h1 = f"Conjugação de <span>{e(inf)}</span>"

    # related verbs: same ending group, neighbours in frequency order
    verbs = DATA[lang]
    idx = [v["infinitive"] for v in verbs].index(inf)
    group = [v for v in verbs if v["group"] == rec["group"]]
    gi = [v["infinitive"] for v in group].index(inf)
    rel = []
    for j in list(range(gi - 4, gi)) + list(range(gi + 1, gi + 5)):
        if 0 <= j < len(group):
            rel.append(group[j])
    rel_html = "".join(
        f'<a href="{q(verb_url(lang, v["infinitive"]))}"><span class="v">{e(v["infinitive"])}</span>'
        f'<span class="g">{e(GLOSSES[lang][v["infinitive"]])}</span></a>' for v in rel)
    rel_title = {"es": "Verbos relacionados", "fr": "Verbes proches", "pt": "Verbos relacionados"}[lang]
    guide_cards = "".join(
        f'<a class="card" href="/{lang}/{L["tense_dir"]}/{x["slug"]}/"><span class="card-title">{e(x["title"])}</span>'
        f'<span class="card-ex">{e(x["en"])}</span><span class="card-go">→</span></a>'
        for x in data_explainers.EXPLAINERS[lang])
    guide_title = {"es": "Los tiempos, explicados", "fr": "Les temps, expliqués",
                   "pt": "Os tempos, explicados"}[lang]

    ld = [{
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Verb Conjugator", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": L["native"], "item": BASE + f"/{lang}/"},
            {"@type": "ListItem", "position": 3, "name": inf, "item": BASE + q(path)}],
    }, {
        "@context": "https://schema.org", "@type": "DefinedTerm",
        "name": inf, "inDefinedTermSet": f"{BASE}/{lang}/", "inLanguage": lang,
        "description": desc,
    }, faq_ld(pairs)]

    legend = {"es": '<p class="legend"><span class="irr-dot">●</span> = la forma se sale del patrón regular de su terminación.</p>',
              "fr": '<p class="legend"><span class="irr-dot">●</span> = la forme s\'écarte du modèle régulier de sa terminaison.</p>',
              "pt": '<p class="legend"><span class="irr-dot">●</span> = a forma sai do padrão regular da sua terminação.</p>'}[lang]

    body = f"""{header(f"/{lang}/")}
<main>
<p class="small"><a href="/">Home</a> · <a href="/{lang}/">{e(L['native'])}</a> · {e(inf)}</p>
<section class="hero">
<h1>{h1}</h1>
<p class="lede">{meaning} {badge}</p>
{strip}
{chips_html}
<p>{e(reg_txt)}</p>
{extra_note}
<p><a class="btn" href="/{lang}/quiz/?verb={q(inf)}">{e(QUIZ_STRINGS[lang]['practise'])}</a>
<button class="speak-btn" type="button" data-speak="{e(pres_line)}" data-lang="{lang}"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.6 5.4a9 9 0 0 1 0 13.2"/></svg>{e(QUIZ_STRINGS[lang]['speak_present'])}</button></p>
</section>
{''.join(sections)}
{legend if n_irr else ''}
{AD_SLOTS}
<section><h2>{e(rel_title)}</h2><div class="verb-grid">{rel_html}</div>
<p><a href="/{lang}/{L['dir_word']}/">→ {'Todos los verbos' if lang == 'es' else ('Tous les verbes' if lang == 'fr' else 'Todos os verbos')}</a></p></section>
<section><h2>{e(guide_title)}</h2><div class="cards">{guide_cards}</div></section>
{faq_html(pairs) if lang == 'es' else faq_html_fr_pt(pairs, lang)}
</main>
<script src="/assets/js/speak.js" defer></script>
{footer({'es': 'Tablas generadas a partir de datos abiertos verificados (ver «About & data sources»). Formas según la ortografía actual.',
          'fr': "Tableaux générés à partir de données ouvertes vérifiées (voir « About & data sources »). Orthographe traditionnelle.",
          'pt': 'Tabelas geradas a partir de dados abertos verificados (ver «About & data sources»). Ortografia pós-Acordo Ortográfico.'}[lang])}
"""
    return head(title, desc, path, lang, ld) + body


def faq_html_fr_pt(pairs, lang):
    h2 = "Questions fréquentes" if lang == "fr" else "Perguntas frequentes"
    items = "".join(f"<h3>{e(qq)}</h3><p>{aa}</p>" for qq, aa in pairs)
    return f'<section class="faq"><h2>{h2}</h2>{items}</section>'


# ------------------------------------------------------- design-elevation
def lang_stats(lang):
    """Real proof numbers from the shipped dataset: (verbs, forms, tenses)."""
    forms = 0
    keys = set()
    for rec in DATA[lang]:
        for (mood, tense), val in rec["tenses"].items():
            if mood == "nonfinite":
                for k2, v2 in val.items():
                    keys.add(("nonfinite", k2))
                    forms += len(v2) if isinstance(v2, list) else 1
            else:
                keys.add((mood, tense))
                forms += len(val) if isinstance(val, list) else 1
    return len(DATA[lang]), forms, len(keys)


def fmt_num(lang, n):
    sep = {"es": ".", "fr": " ", "pt": "."}.get(lang, ",")
    return f"{n:,}".replace(",", sep)


HERO_VERB = {"es": ("ser", ("indicativo", "presente")),
             "fr": ("être", ("indicatif", "present")),
             "pt": ("ser", ("indicativo", "presente"))}


def hero_panel(lang, link_text=None):
    """The product visual: a real verb's real present-tense paradigm,
    rendered by the same tense_card() the verb pages use."""
    inf, (mood, tense) = HERO_VERB[lang]
    rec = next(v for v in DATA[lang] if v["infinitive"] == inf)
    card = tense_card(lang, rec, mood, tense, irr_of(lang, rec))
    link = link_text or QUIZ_STRINGS[lang]["table_link"]
    return (f'<div class="hero-panel"><div class="hero-panel-head">'
            f'<span class="hp-verb">{e(inf)}</span>'
            f'<span class="hp-gloss">{e(LANGS[lang]["native"])} · {e(GLOSSES[lang][inf])}</span>'
            f'<a href="{q(verb_url(lang, inf))}">{e(link)} →</a></div>{card}</div>')


def proof_row(stats):
    items = "".join(
        f'<div class="stat"><span class="stat-num">{e(num)}</span>'
        f'<span class="stat-label">{e(label)}</span></div>' for num, label in stats)
    return f'<div class="proof-row">{items}</div>'


def closing_band(eyebrow, promise, cta_html, fine):
    return (f'<section class="closing-band bleed"><p class="eyebrow">{e(eyebrow)}</p>'
            f'<h2>{promise}</h2><p>{cta_html}</p>'
            f'<p class="fine">{e(fine)}</p></section>')


# ---------------------------------------------------------------- lang home
def lang_home(lang):
    L = LANGS[lang]
    verbs = DATA[lang]
    path = f"/{lang}/"
    top = verbs[:24]
    grid = "".join(
        f'<a href="{q(verb_url(lang, v["infinitive"]))}"><span class="v">{e(v["infinitive"])}</span>'
        f'<span class="g">{e(GLOSSES[lang][v["infinitive"]])}</span></a>' for v in top)
    expl = data_explainers.EXPLAINERS[lang]
    cards = "".join(
        f'<a class="card" href="/{lang}/{L["tense_dir"]}/{x["slug"]}/"><span class="card-title">{e(x["title"])}</span>'
        f'<span class="card-ex">{e(x["en"])}</span><span class="card-go">→</span></a>' for x in expl)
    # Eyebrow strings reuse each language's existing on-page vocabulary.
    eb = {
        "es": ["01 · Verbos", "02 · Quiz", "03 · Tiempos", "04 · Conjugador", "05 · Preguntas"],
        "fr": ["01 · Verbes", "02 · Quiz", "03 · Temps", "04 · Conjugueur", "05 · Questions"],
        "pt": ["01 · Verbos", "02 · Quiz", "03 · Tempos", "04 · Conjugador", "05 · Perguntas"],
    }[lang]

    if lang == "es":
        title = "Conjugador de verbos en español | Verb Conjugator"
        desc = "Conjuga verbos en español: 500 fichas completas con presente, pretérito, subjuntivo e imperativo, formas irregulares en rojo y conjugador regular para el resto."
        h1 = "Conjugador de verbos en <span>español</span>"
        lede = "Escribe un infinitivo y obtén su conjugación completa: todos los modos y tiempos, con las formas irregulares marcadas en rojo. 500 verbos con ficha propia y un conjugador de patrones regulares para cualquier otro."
        search_label = "Busca un verbo o una forma en español"
        placeholder = "hablar, tener… o una forma: fui, tengo, era…"
        nomatch = 'Sin ficha para ese verbo. Prueba el <a href="#conjugador" data-reg-link>conjugador regular</a>: conjuga el patrón de cualquier infinitivo.'
        top_title = "Los verbos más buscados"
        all_link = "Ver los 500 verbos de la A a la Z →"
        expl_title = "Los tiempos, explicados"
        tool_title = "Conjugador de verbos regulares"
        tool_txt = "¿Tu verbo no tiene ficha? Si es regular, aquí está su conjugación completa al instante. Ojo: los verbos con cambios de raíz (pensar → pienso) y los irregulares no siguen este patrón — esos tienen su ficha propia arriba."
        tool_btn = "Conjugar"
        tool_err = "Escribe un infinitivo acabado en -ar, -er o -ir."
        tool_ph = "amar, temer, partir…"
    elif lang == "fr":
        title = "Conjugaison des verbes français | Verb Conjugator"
        desc = "Conjuguez les verbes français : 500 fiches complètes, présent, passé composé, subjonctif, impératif, formes irrégulières en rouge et conjugueur régulier."
        h1 = "Conjugaison des verbes <span>français</span>"
        lede = "Tapez un infinitif et obtenez sa conjugaison complète : tous les modes et tous les temps, avec les formes irrégulières signalées en rouge. 500 verbes avec leur page complète, plus un conjugueur de modèles réguliers pour tous les autres."
        search_label = "Cherchez un verbe ou une forme en français"
        placeholder = "parler, être… ou une forme : suis, allais, fait…"
        nomatch = 'Pas de fiche pour ce verbe. Essayez le <a href="#conjugueur" data-reg-link>conjugueur régulier</a> : il conjugue le modèle de n\'importe quel infinitif.'
        top_title = "Les verbes les plus cherchés"
        all_link = "Voir les 500 verbes de A à Z →"
        expl_title = "Les temps, expliqués"
        tool_title = "Conjugueur de verbes réguliers"
        tool_txt = "Votre verbe n'a pas de fiche ? S'il est régulier, voici sa conjugaison complète, tout de suite. Attention : les verbes irréguliers ne suivent pas ce modèle — ils ont leur fiche propre ci-dessus. Le modèle utilise l'auxiliaire avoir ; une petite famille de verbes (aller, venir, partir…) prend être au passé composé."
        tool_btn = "Conjuguer"
        tool_err = "Tapez un infinitif en -er, -ir, -re ou -oir."
        tool_ph = "aimer, finir, vendre, recevoir…"
    else:
        title = "Conjugação de verbos em português | Verb Conjugator"
        desc = "Conjugue verbos em português: 500 fichas completas com presente, pretérito, subjuntivo, imperativo e infinitivo pessoal, irregulares a vermelho. Grátis."
        h1 = "Conjugação de verbos em <span>português</span>"
        lede = "Escreva um infinitivo e veja a conjugação completa: todos os modos e tempos — incluindo o infinitivo pessoal — com as formas irregulares marcadas a vermelho. 500 verbos com ficha completa e um conjugador de padrões regulares para qualquer outro."
        search_label = "Procure um verbo ou uma forma em português"
        placeholder = "falar, fazer… ou uma forma: fiz, sou, era…"
        nomatch = 'Sem ficha para esse verbo. Experimente o <a href="#conjugador" data-reg-link>conjugador regular</a>: conjuga o padrão de qualquer infinitivo.'
        top_title = "Os verbos mais procurados"
        all_link = "Ver os 500 verbos de A a Z →"
        expl_title = "Os tempos, explicados"
        tool_title = "Conjugador de verbos regulares"
        tool_txt = "O seu verbo não tem ficha? Se for regular, aqui está a conjugação completa dele, na hora. Atenção: verbos com troca de vogal (durmo/dormes) e irregulares não seguem este padrão — esses têm ficha própria acima."
        tool_btn = "Conjugar"
        tool_err = "Escreva um infinitivo acabado em -ar, -er ou -ir."
        tool_ph = "amar, temer, partir…"

    vc = {
        "persons": L["persons"], "impPersons": L["imp_persons"],
        "tenseLabels": {k: v[0] for k, v in L["tense_labels"].items()},
        "moodOrder": [m for m, _ in L["moods"]] + ["nonfinite"],
        "moodLabels": dict(L["moods"]),
    }
    vc["moodLabels"]["nonfinite"] = {"es": "Formas no personales", "fr": "Formes non personnelles",
                                     "pt": "Formas nominais"}[lang]
    for nf_key, nf_label in L["nonfinite"]:
        vc["tenseLabels"][f"nonfinite|{nf_key}"] = nf_label
    if lang == "pt":
        vc["tenseLabels"]["nonfinite|infinitivo_pessoal"] = "Infinitivo pessoal"
    tool = f"""<section class="tool" id="{L['tool_anchor']}" data-regular-tool="{lang}" data-reg-error="{e(tool_err)}">
<p class="eyebrow">{e(eb[3])}</p>
<h2>{e(tool_title)}</h2>
<p>{tool_txt}</p>
<label class="finder">{e(tool_title)}<input data-reg-input type="text" placeholder="{e(tool_ph)}" autocomplete="off"></label>
<button class="btn" data-reg-btn type="button">{e(tool_btn)}</button>
<div data-reg-out></div>
</section>
<script>window.VC={json.dumps(vc, ensure_ascii=False)};</script>
<script src="/assets/js/regular.js" defer></script>"""

    faq_pairs = {
        "es": [("¿Cuántos verbos puedo conjugar aquí?", "500 verbos con ficha completa — los más usados y buscados del español — y cualquier verbo regular con el conjugador de patrones de esta página."),
               ("¿Cómo sé si una forma es irregular?", "Las formas que se salen del patrón regular de su terminación van en rojo con ● en cada tabla, y cada ficha lleva la etiqueta «Regular» o «Irregular»."),
               ("¿Qué personas muestran las tablas?", "Yo, tú, él/ella/usted, nosotros, vosotros y ellos/ellas/ustedes: la conjugación completa con vosotros, como se usa en España.")],
        "fr": [("Combien de verbes puis-je conjuguer ici ?", "500 verbes avec une page complète — les plus utilisés et les plus cherchés du français — et n'importe quel verbe régulier grâce au conjugueur de modèles de cette page."),
               ("Comment repérer une forme irrégulière ?", "Les formes qui s'écartent du modèle régulier sont en rouge avec ● dans chaque tableau, et chaque fiche porte la mention « Régulier » ou « Irrégulier »."),
               ("Le passé simple est-il inclus ?", "Oui, pour les 500 verbes : présent, imparfait, passé simple, futur, conditionnel, subjonctif, impératif et tous les temps composés.")],
        "pt": [("Quantos verbos posso conjugar aqui?", "500 verbos com ficha completa — os mais usados e procurados do português — e qualquer verbo regular com o conjugador de padrões desta página."),
               ("Como sei se uma forma é irregular?", "As formas fora do padrão regular aparecem a vermelho com ● em cada tabela, e cada ficha traz a etiqueta «Regular» ou «Irregular»."),
               ("A conjugação é a do Brasil ou a de Portugal?", "As tabelas trazem as seis pessoas completas (eu, tu, ele/você, nós, vós, eles/vocês) na ortografia pós-Acordo Ortográfico — a mesma base serve os dois lados do Atlântico.")],
    }[lang]

    ld = [webpage_ld(title, desc, path, lang), faq_ld(faq_pairs)]
    n_verbs, n_forms, n_tenses = lang_stats(lang)
    proof = proof_row([
        (str(n_verbs), {"es": "verbos con ficha completa", "fr": "verbes avec page complète",
                        "pt": "verbos com ficha completa"}[lang]),
        (fmt_num(lang, n_forms), {"es": "formas", "fr": "formes", "pt": "formas"}[lang]),
        (str(n_tenses), {"es": "tiempos", "fr": "temps", "pt": "tempos"}[lang]),
    ])
    note = {'es': '500 verbos con tablas completas verificadas a partir de datos abiertos. Ortografía actual; paradigma con tú/vosotros.',
            'fr': '500 verbes avec tableaux complets vérifiés à partir de données ouvertes. Orthographe traditionnelle.',
            'pt': '500 verbos com tabelas completas verificadas a partir de dados abertos. Ortografia pós-Acordo Ortográfico.'}[lang]
    hero_inf, (hero_mood, hero_tense) = HERO_VERB[lang]
    hero_rec = next(v for v in verbs if v["infinitive"] == hero_inf)
    hero_pres = hero_rec["tenses"][(hero_mood, hero_tense)]
    hero_line = ", ".join(pronoun_form(lang, L["persons"][i], hero_pres[i]) for i in range(6))
    en_sec = {
        "es": ("Spanish verb conjugator — for English speakers",
               f"Learning Spanish? Search any infinitive above — or a conjugated form you met in a text, like <strong>fui</strong> or <strong>tengo</strong> — and open its full conjugation chart: present, preterite, imperfect, future, subjunctive and imperative, with irregular forms marked in red. Start with <a href=\"/es/ser/\">ser</a> (to be): {e(hero_line)}. Every one of the 500 verb pages works the same way, and the <a href=\"/es/quiz/\">conjugation quiz</a> turns the charts into memory."),
        "fr": ("French verb conjugator — for English speakers",
               f"Learning French? Search any infinitive above — or a conjugated form you met in a text, like <strong>suis</strong> or <strong>allés</strong> — and open its full conjugation chart: présent, passé composé, imparfait, futur, subjonctif and impératif, with irregular forms marked in red and the avoir/être auxiliary shown. Start with <a href=\"/fr/%C3%AAtre/\">être</a> (to be): {e(hero_line)}. Every one of the 500 verb pages works the same way, and the <a href=\"/fr/quiz/\">conjugation quiz</a> turns the charts into memory."),
        "pt": ("Portuguese verb conjugator — for English speakers",
               f"Learning Portuguese? Search any infinitive above — or a conjugated form you met in a text, like <strong>fiz</strong> or <strong>sou</strong> — and open its full conjugation chart: present, preterite, imperfect, future, subjunctive, imperative and the personal infinitive, with irregular forms marked in red. Start with <a href=\"/pt/ser/\">ser</a> (to be): {e(hero_line)}. Every one of the 500 verb pages works the same way, and the <a href=\"/pt/quiz/\">conjugation quiz</a> turns the charts into memory."),
    }[lang]
    en_section = f'<section lang="en"><h2>{e(en_sec[0])}</h2><p>{en_sec[1]}</p></section>'
    closing = closing_band(
        L['native'], h1 + ".",
        f'<a class="btn btn-light" href="/{lang}/{L["dir_word"]}/">{e(all_link)}</a>', note)
    body = f"""{header(f"/{lang}/")}
<main>
<section class="hero hero-band bleed">
<p class="eyebrow">{e(L['native'])}</p>
<h1>{h1}.</h1>
<p class="lede">{lede}</p>
<div class="hero-search">
<div data-search="{lang}" data-nomatch="{e(nomatch)}">
<label class="finder">{e(search_label)}<input type="text" placeholder="{e(placeholder)}" autocomplete="off"></label>
<div class="search-results" data-results></div>
<p class="dict-status" data-status></p>
</div>
</div>
{proof}
{hero_panel(lang)}
</section>
<section><p class="eyebrow">{e(eb[0])}</p><h2>{e(top_title)}</h2><div class="verb-grid">{grid}</div>
<p><a href="/{lang}/{L['dir_word']}/">{e(all_link)}</a></p></section>
<section class="tool"><p class="eyebrow">{e(eb[1])}</p><h2>{e(QUIZ_STRINGS[lang]['promo_title'])}</h2>
<p>{e(QUIZ_STRINGS[lang]['promo_txt'])}</p>
<p><a class="btn" href="/{lang}/quiz/">{e(QUIZ_STRINGS[lang]['promo_btn'])}</a></p></section>
{AD_SLOTS}
<section class="band band-tint bleed"><p class="eyebrow">{e(eb[2])}</p><h2>{e(expl_title)}</h2><div class="cards">{cards}</div></section>
{tool}
{en_section}
<p class="eyebrow">{e(eb[4])}</p>
{faq_html(faq_pairs) if lang == 'es' else faq_html_fr_pt(faq_pairs, lang)}
{closing}
</main>
<script src="/assets/js/search.js" defer></script>
{footer(note)}
"""
    return head(title, desc, path, lang, ld, alternates=[("es", "/es/"), ("fr", "/fr/"), ("pt", "/pt/"), ("x-default", "/")]) + body


# ---------------------------------------------------------------- A–Z index
def az_index(lang):
    L = LANGS[lang]
    verbs = sorted(DATA[lang], key=lambda v: v["infinitive"])
    letters = {}
    for v in verbs:
        first = v["infinitive"][0].upper()
        letters.setdefault(first, []).append(v)
    blocks = []
    for letter in sorted(letters):
        grid = "".join(
            f'<a href="{q(verb_url(lang, v["infinitive"]))}"><span class="v">{e(v["infinitive"])}</span>'
            f'<span class="g">{e(GLOSSES[lang][v["infinitive"]])}</span></a>' for v in letters[letter])
        blocks.append(f'<h2 class="letter-head">{e(letter)}</h2><div class="verb-grid">{grid}</div>')
    titles = {"es": ("Todos los verbos en español — A a la Z", "Todos los verbos en español, de la A a la Z: las 500 fichas completas con todos los tiempos y modos, el significado en inglés y las formas irregulares marcadas."),
              "fr": ("Tous les verbes français — de A à Z", "Tous les verbes français, de A à Z : les 500 fiches complètes avec tous les temps et modes, le sens en anglais et les formes irrégulières signalées en rouge."),
              "pt": ("Todos os verbos em português — de A a Z", "Todos os verbos em português, de A a Z: as 500 fichas completas com todos os tempos e modos, o significado em inglês e as formas irregulares marcadas.")}
    title, desc = titles[lang]
    guide_cards = "".join(
        f'<a class="card" href="/{lang}/{L["tense_dir"]}/{x["slug"]}/"><span class="card-title">{e(x["title"])}</span>'
        f'<span class="card-ex">{e(x["en"])}</span><span class="card-go">→</span></a>'
        for x in data_explainers.EXPLAINERS[lang])
    guide_title = {"es": "Los tiempos, explicados", "fr": "Les temps, expliqués",
                   "pt": "Os tempos, explicados"}[lang]
    h1 = {"es": "Todos los verbos en <span>español</span>", "fr": "Tous les verbes <span>français</span>",
          "pt": "Todos os verbos em <span>português</span>"}[lang]
    body = f"""{header(f"/{lang}/")}
<main>
<p class="small"><a href="/">Home</a> · <a href="/{lang}/">{e(L['native'])}</a></p>
<section class="hero"><h1>{h1}</h1><p class="lede">{e(desc)}</p></section>
{''.join(blocks)}
<section><h2>{e(guide_title)}</h2><div class="cards">{guide_cards}</div>
<p><a href="/{lang}/quiz/">Quiz →</a></p></section>
</main>
{footer('')}
"""
    path = f"/{lang}/{L['dir_word']}/"
    ld = [webpage_ld(title, desc, path, lang, "CollectionPage"),
          breadcrumb_ld(lang, title, path)]
    return head(title, desc, path, lang, ld,
                alternates=[("es", "/es/verbos/"), ("fr", "/fr/verbes/"),
                            ("pt", "/pt/verbos/"), ("x-default", "/")]) + body


# ---------------------------------------------------------------- explainer
def explainer_page(lang, x):
    L = LANGS[lang]
    path = f"/{lang}/{L['tense_dir']}/{x['slug']}/"
    title = f"{x['title']} — {L['native']} | {BRAND}"
    if len(title) > 60:
        title = f"{x['title']} — {L['native']}"
    if len(title) > 60:
        title = x["title"]
    # description: whole sentences from the explainer's own "use" text,
    # fitted to 140-160 chars (never truncated mid-word)
    desc = ""
    for sentence in re.split(r"(?<=[.!?])\s+", x["use"]):
        cand = (desc + " " + sentence).strip() if desc else sentence
        if len(cand) <= 160:
            desc = cand
        elif desc:
            break
        else:  # first sentence alone is too long: cut at a clause boundary
            cut = max(sentence.rfind(sep, 0, 160) for sep in (", ", ": ", "; "))
            desc = sentence[:cut].rstrip(",;:") + "." if cut >= 130 else sentence[:157].rsplit(" ", 1)[0] + "…"
            break
        if len(desc) >= 140:
            break
    if len(desc) < 140:
        suffixes = {"es": [" Con ejemplos completos y la formación paso a paso.",
                           " Con ejemplos y formación paso a paso.", " Con ejemplos completos."],
                    "fr": [" Avec exemples complets et formation pas à pas.",
                           " Avec exemples et formation pas à pas.", " Avec exemples complets."],
                    "pt": [" Com exemplos completos e a formação passo a passo.",
                           " Com exemplos e formação passo a passo.", " Com exemplos completos."]}[lang]
        desc += next((x2 for x2 in suffixes if 140 <= len(desc) + len(x2) <= 160), suffixes[-1])
    formation = "".join(f"<li>{e(f)}</li>" for f in x["formation"])
    tables = []
    by_inf = {v["infinitive"]: v for v in DATA[lang]}
    for minf in x["models"]:
        rec = by_inf[minf]
        irr = irr_of(lang, rec)
        cards = []
        for key in x["keys"]:
            mood, tense = key.split("|")
            if mood == "nonfinite":
                forms = rec["tenses"][("nonfinite", "")][tense]
                if isinstance(forms, list):
                    cards.append(tense_card(lang, rec, "nonfinite", "infinitivo_pessoal", irr))
                continue
            cards.append(tense_card(lang, rec, mood, tense, irr))
        tables.append(f'<h3><a href="{q(verb_url(lang, minf))}">{e(minf)}</a> — {e(GLOSSES[lang][minf])}</h3>'
                      f'<div class="tense-grid">{"".join(cards)}</div>')
    others = "".join(
        f'<a class="card" href="/{lang}/{L["tense_dir"]}/{o["slug"]}/"><span class="card-title">{e(o["title"])}</span>'
        f'<span class="card-ex">{e(o["en"])}</span><span class="card-go">→</span></a>'
        for o in data_explainers.EXPLAINERS[lang] if o["slug"] != x["slug"])
    form_h = {"es": "Cómo se forma", "fr": "Comment ça se forme", "pt": "Como se forma"}[lang]
    use_h = {"es": "Cuándo se usa", "fr": "Quand l'utiliser", "pt": "Quando se usa"}[lang]
    ex_h = {"es": "Ejemplos completos", "fr": "Exemples complets", "pt": "Exemplos completos"}[lang]
    watch_h = {"es": "Ojo con…", "fr": "Attention à…", "pt": "Cuidado com…"}[lang]
    more_h = {"es": "Más tiempos", "fr": "Autres temps", "pt": "Mais tempos"}[lang]
    all_verbs = {"es": "Todos los verbos de la A a la Z →", "fr": "Tous les verbes de A à Z →",
                 "pt": "Todos os verbos de A a Z →"}[lang]
    body = f"""{header(f"/{lang}/")}
<main>
<p class="small"><a href="/">Home</a> · <a href="/{lang}/">{e(L['native'])}</a></p>
<section class="hero"><h1>{e(x['title'])}</h1></section>
<section><h2>{use_h}</h2><p>{e(x['use'])}</p></section>
<section><h2>{form_h}</h2><ul class="notes">{formation}</ul></section>
{AD_SLOTS}
<section><h2>{ex_h}</h2>{''.join(tables)}</section>
<section><h2>{watch_h}</h2><p>{e(x['watch'])}</p></section>
<section><h2>{more_h}</h2><div class="cards">{others}</div></section>
<p><a href="/{lang}/quiz/">Quiz →</a> · <a href="/{lang}/{L['dir_word']}/">{e(all_verbs)}</a></p>
</main>
{footer('')}
"""
    ld = [{"@context": "https://schema.org", "@type": "LearningResource",
           "name": x["title"], "description": desc, "url": BASE + q(path),
           "inLanguage": lang, "learningResourceType": "grammar guide"},
          breadcrumb_ld(lang, x["title"], path)]
    return head(title, desc, path, lang, ld) + body


# ---------------------------------------------------------------- root home
def root_home():
    title = "Verb Conjugator — Spanish, French & Portuguese verbs"
    desc = ("Full conjugation tables for 500 verbs each in Spanish, French and Portuguese: every mood "
            "and tense, irregular forms highlighted, plus quizzes and explainers.")
    lang_cards = "".join(
        f'<a class="lang-card" href="/{code}/"><span class="lc-name">{e(L["native"])}</span>'
        f'<span class="lc-sub">{e(sub)}</span></a>'
        for code, L, sub in [
            ("es", LANGS["es"], "Conjugación completa — 500 verbos + conjugador regular"),
            ("fr", LANGS["fr"], "Conjugaison complète — 500 verbes + conjugueur régulier"),
            ("pt", LANGS["pt"], "Conjugação completa — 500 verbos + conjugador regular")])
    famous = [("es", "ser"), ("es", "tener"), ("fr", "être"), ("fr", "aller"),
              ("pt", "fazer"), ("pt", "ir"), ("es", "haber"), ("fr", "faire")]
    fgrid = "".join(
        f'<a href="{q(verb_url(l, i))}"><span class="v">{e(i)}</span>'
        f'<span class="g">{e(LANGS[l]["native"])} · {e(GLOSSES[l][i])}</span></a>' for l, i in famous)
    pairs = [
        ("Is Verb Conjugator free?", "Yes — every table, every explainer and the regular-pattern conjugator are free, with no sign-up."),
        ("How do I know the forms are right?", "The tables come from open conjugation datasets (verbecc / Verbiste lineage), were cross-checked against a second independent engine (99.9% of 80,235 cells agree; every difference was reviewed), and the most-searched irregular verbs were verified form by form. See the About page for sources and licences."),
        ("How do I conjugate a Spanish, French or Portuguese verb?", "Pick the language, search the infinitive (hablar, parler, falar) — or any conjugated form you have met, like fui, suis or fiz — and open the verb's page: every mood and tense is in one chart, with irregular forms marked in red."),
        ("What if my verb has no page?", "Each language has 500 full verb pages. For any other regular verb, the language homepages include a regular-pattern conjugator that builds the full table instantly — clearly labelled as the regular pattern."),
    ]
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": BASE + "/",
           "description": desc, "inLanguage": ["en", "es", "fr", "pt"]}, faq_ld(pairs)]
    total_forms = sum(lang_stats(l)[1] for l in LANGS)
    proof = proof_row([("1,500", "verbs with full tables"),
                       (f"{total_forms:,}", "forms"),
                       ("3", "languages")])
    note = "Tables generated from open, verified conjugation data — sources and licences on the About page."
    closing = closing_band(
        "Spanish · French · Portuguese", "Every verb. Every tense. <span>One page.</span>",
        '<a class="btn btn-light" href="/es/">Español</a> '
        '<a class="btn btn-light" href="/fr/">Français</a> '
        '<a class="btn btn-light" href="/pt/">Português</a>', note)
    body = f"""{header("/")}
<main>
<section class="hero hero-band bleed">
<p class="eyebrow">Spanish · French · Portuguese</p>
<h1>Every verb. Every tense. <span>One page.</span></h1>
<p class="lede">Full conjugation tables for 500 of the most-used verbs in Spanish, French and Portuguese —
indicative, subjunctive, conditional, imperative and the non-finite forms — with every irregular form
highlighted, plus a regular-pattern conjugator for any other verb.</p>
<div class="lang-cards">{lang_cards}</div>
{proof}
{hero_panel("es", "Read the whole table")}
</section>
<section><p class="eyebrow">01 · Irregular verbs</p><h2>The famous irregulars</h2><div class="verb-grid">{fgrid}</div></section>
{AD_SLOTS}
<section class="band band-tint bleed"><p class="eyebrow">02 · Search</p><h2>How it works</h2>
<div class="steps">
<div class="step"><strong>1 · Pick your language</strong>Spanish, French or Portuguese — each with its own native interface and its own 500-verb library.</div>
<div class="step"><strong>2 · Search the infinitive — or any form</strong>Accent-insensitive search: “etre” finds être, and a conjugated form like “fui” or “suis” finds its verb.</div>
<div class="step"><strong>3 · Read the whole table</strong>Every mood and tense on one page. Forms that break the regular pattern are marked in red.</div>
</div></section>
<p class="eyebrow">03 · Questions</p>
{faq_html(pairs)}
{closing}
</main>
{footer(note)}
"""
    return head(title, desc, "/", "en", ld, alternates=[("es", "/es/"), ("fr", "/fr/"), ("pt", "/pt/"), ("x-default", "/")]) + body


def about_page():
    title = "About & data sources | Verb Conjugator"
    desc = "How Verb Conjugator's tables are built: open conjugation datasets, licences, independent cross-checks, golden checks and the orthography choices we made."
    body = f"""{header("/about/")}
<main>
<section class="hero"><h1>About <span>Verb Conjugator</span></h1>
<p class="lede">Verb Conjugator gives the full conjugation of 500 of the most-used verbs in Spanish, French and
Portuguese — every mood and tense on one page, irregular forms highlighted — plus tense explainers written
natively in each language and a regular-pattern conjugator for verbs beyond the 500.</p></section>
<section><h2>Where the data comes from</h2>
<ul class="notes">
<li><strong>Conjugation tables</strong> were generated with <strong>verbecc</strong> 2.1.0 (open source, LGPL-3.0),
whose French data derives from the <strong>Verbiste</strong> project and whose Spanish/Portuguese datasets are
community-maintained open data. The tables themselves are factual language data.</li>
<li><strong>Cross-check:</strong> every table was independently regenerated with a second engine,
<strong>mlconjug3</strong> (MIT). Of 80,235 compared forms, 99.90% agree; every remaining difference was
reviewed by hand — most were errors or pre-reform spellings in one of the two engines, and the corrected
form is what this site shows.</li>
<li><strong>Golden check:</strong> 118 hand-verified forms of the most-searched irregular verbs
(ser, ir, tener, estar, haber · être, avoir, aller, faire · ser, ir, ter, estar, fazer) match standard
references exactly, and the Portuguese verb <em>ir</em> was additionally verified against a published
reference table.</li>
<li><strong>Verb selection</strong> follows the OpenSubtitles frequency lists (via the FrequencyWords project):
the verbs people actually use and search, in order.</li>
<li><strong>English meanings</strong> were written for this site, one per verb.</li>
</ul></section>
<section><h2>Choices we made</h2>
<ul class="notes">
<li><strong>Spanish</strong> tables use the full tú/vosotros paradigm (as in Spain). The Argentinian voseo is not shown.</li>
<li><strong>Portuguese</strong> uses post-Acordo Ortográfico spelling (veem, leem, deem — not vêem, lêem, dêem) and shows all six persons, tu and vós included.</li>
<li><strong>French</strong> uses traditional spelling (the 1990 rectifications are not applied).</li>
<li><strong>Highlighting:</strong> a form is marked irregular when it differs from the regular paradigm of its own ending group — the same rule the built-in regular conjugator applies.</li>
<li>A small number of verbs whose datasets disagreed with standard references were corrected by hand; each correction is documented in the project repository (DATA_SOURCES.md).</li>
</ul></section>
<section><h2>Licences</h2>
<p>verbecc is distributed under the GNU Lesser General Public License v3.0; its French dataset derives from
Verbiste (GPL/LGPL family). mlconjug3 is MIT-licensed and was used only as a cross-check. Frequency lists come
from OpenSubtitles via FrequencyWords. This site ships generated factual tables, not the datasets themselves.</p>
</section>
</main>
{footer("")}
"""
    return head(title, desc, "/about/", "en",
                [webpage_ld(title, desc, "/about/"), breadcrumb_ld(None, "About", "/about/")]) + body


def privacy_page():
    title = "Privacy | Verb Conjugator"
    desc = "Verb Conjugator privacy: no accounts, no sign-up, tools that run in your browser, quiz scores kept only on your device, and what advertising may store."
    body = f"""{header()}
<main>
<section class="hero"><h1>Privacy</h1></section>
<section><h2>The short version</h2>
<p>Verb Conjugator has no accounts and no sign-up. We do not ask for your name, email or any personal
information, and the conjugation tools run entirely in your browser.</p></section>
<section><h2>What is stored</h2>
<ul class="notes">
<li>Nothing about your searches is sent to us: the verb index loads once from this same site and searching happens on your device.</li>
<li>Quiz scores and streaks are kept only in your own browser's local storage, on your device; they are never sent to us.</li>
<li>Standard server logs (page requested, browser type, approximate region) may be kept by our hosting provider for security and statistics.</li>
<li>When advertising is enabled on this site, the ad network may use cookies to measure and personalise ads, as described in its own policy.</li>
</ul></section>
<section><h2>Contact</h2>
<p>Verb Conjugator is part of the WebMint family of free tools: <a href="https://webmintpk.pages.dev">webmintpk.pages.dev</a>.</p></section>
</main>
{footer("")}
"""
    return head(title, desc, "/privacy/", "en",
                [webpage_ld(title, desc, "/privacy/"), breadcrumb_ld(None, "Privacy", "/privacy/")]) + body


def not_found():
    body = f"""{header()}
<main>
<section class="hero"><h1>Page not found</h1>
<p class="lede">That page does not exist. Pick a language to start conjugating:
<a href="/es/">Español</a> · <a href="/fr/">Français</a> · <a href="/pt/">Português</a>.</p></section>
</main>
{footer("")}
"""
    return head("404 — Verb Conjugator", "That page does not exist on Verb Conjugator. Pick Spanish, French or Portuguese to search 500 full conjugation tables per language, free with no sign-up.", "/404.html", "en") + body


# ---------------------------------------------------------------- quiz
# Quiz tense set: present indicative + one past, per language. Keys must
# match assets/js/quiz.js QUIZ_TENSES and the dataset's "mood|tense" keys.
QUIZ_TENSES = {
    "es": ["indicativo|presente", "indicativo|preterito"],
    "fr": ["indicatif|present", "indicatif|passe_compose"],
    "pt": ["indicativo|presente", "indicativo|perfeito"],
}

QUIZ_STRINGS = {
    "es": dict(
        title="Quiz de conjugación en español | Verb Conjugator",
        desc="Quiz gratuito de conjugación en español: escribe la forma en presente y pretérito de los 500 verbos, con corrección al instante y racha en el navegador.",
        kicker="Modo práctica", h1='Del vistazo a la memoria: <span>quiz de conjugación</span>',
        lede="Ver las tablas ayuda; escribir las formas las fija. Este quiz te pide una forma — verbo, tiempo y persona — y te corrige al instante. Las preguntas salen de las mismas tablas verificadas de este sitio: ni una forma inventada. Es gratis y sin registro.",
        honest="Con honestidad: el quiz entrena la escritura de las formas, no la conversación ni la escucha. Tu puntuación y tu racha se guardan solo en este navegador; nadie más las ve.",
        setup="Elige tu práctica", tenses="Tiempos", mode="Verbos",
        mode_all="Regulares e irregulares", mode_reg="Solo regulares",
        start="Empezar", write_label="Escribe la forma:", placeholder="tu respuesta…",
        check="Comprobar", next="Siguiente →",
        correct="¡Correcto!", wrong="No es esa. La forma correcta es «{a}».",
        accent="Casi: la forma es esa, pero la ortografía exacta es «{a}» (fíjate en las tildes). Cuenta como fallo.",
        score="Puntuación: {c} de {n}", streak="Racha: {s}",
        best="Mejor racha: {b} · Aciertos totales: {c} de {n} — guardado solo en tu navegador",
        seeded="Estás practicando solo el verbo «{v}».", table_link="Ver su tabla completa",
        all_link="Practicar todos los verbos", empty="Elige al menos un tiempo.",
        session="Tipo de sesión",
        session_practice="Práctica libre (corrección al instante y repetición espaciada)",
        session_exam="Práctica estilo examen: 20 preguntas, 30 segundos por pregunta y corrección solo al final",
        speak="Escuchar (voz del dispositivo)",
        speak_present="Escuchar el presente (voz del dispositivo)",
        mastery_link="Ver mi mapa de dominio →",
        sr_note="Repetición espaciada: cada respuesta mueve esa forma entre cajas (método de Leitner). Las formas que ya dominas dejan de preguntarse y vuelven solo cuando toca repasarlas: caja 2 a los 2 días, caja 3 a los 5 días, caja 4 a los 12 días; la caja 5 es «dominada». Todo se guarda solo en tu navegador.",
        progress="Pregunta {i} de {n}", time_left="Tiempo: {s} s",
        exam_done="Resultado: {c} de {n}", yours="Tu respuesta: «{g}»", no_answer="(sin respuesta)",
        promo_title="Quiz de conjugación",
        promo_txt="Pon a prueba lo que ves en las tablas: escribe las formas en presente y pretérito, con corrección al instante y tu racha guardada en tu navegador. Gratis, sin registro.",
        promo_btn="Practicar ahora →", practise="Practica este verbo en el quiz →",
        faq=[("¿De dónde salen las preguntas del quiz?", "De las mismas tablas de este sitio: cada pregunta toma una forma real de la ficha de un verbo de los 500, así que la respuesta correcta es siempre la forma de la tabla, nunca una inventada."),
             ("¿Dónde se guarda mi puntuación?", "Solo en tu navegador (localStorage): tu puntuación, tu racha actual y tu mejor racha. No hay cuentas ni se envía nada a ningún servidor."),
             ("¿Qué es la repetición espaciada?", "Cada forma que practicas vive en una caja de Leitner guardada en tu navegador. Si aciertas, la forma sube de caja y tarda más en volver (2, 5 o 12 días); si fallas, vuelve a la caja 1. Las formas de la caja 5 se retiran como dominadas. Así el quiz deja de preguntarte lo que ya sabes."),
             ("¿La práctica estilo examen es un examen oficial?", "No. Es solo una práctica con formato de examen — 20 preguntas, tiempo por pregunta y la corrección al final — sin ninguna afiliación ni validez oficial."),
             ("¿Cómo funciona la pronunciación?", "El botón de escucha usa la voz de síntesis de tu propio dispositivo (la del navegador), no grabaciones de estudio; por eso se etiqueta como «voz del dispositivo»."),
             ("¿El quiz es gratis?", "Sí, como todo el sitio: gratis y sin registro.")],
    ),
    "fr": dict(
        title="Quiz de conjugaison française | Verb Conjugator",
        desc="Quiz gratuit de conjugaison française : écrivez la forme correcte au présent et au passé composé des 500 verbes, correction immédiate, score dans le navigateur.",
        kicker="Mode entraînement", h1='Des tableaux à la mémoire : <span>quiz de conjugaison</span>',
        lede="Lire les tableaux aide ; écrire les formes les ancre. Ce quiz vous demande une forme — verbe, temps et personne — et vous corrige aussitôt. Les questions viennent des mêmes tableaux vérifiés que ce site : aucune forme inventée. C'est gratuit et sans inscription.",
        honest="En toute honnêteté : le quiz entraîne l'écriture des formes, pas la conversation ni l'écoute. Votre score et votre série sont gardés uniquement dans ce navigateur ; personne d'autre ne les voit.",
        setup="Choisissez votre entraînement", tenses="Temps", mode="Verbes",
        mode_all="Réguliers et irréguliers", mode_reg="Réguliers seulement",
        start="Commencer", write_label="Écrivez la forme :", placeholder="votre réponse…",
        check="Vérifier", next="Suivant →",
        correct="Correct !", wrong="Non. La forme correcte est « {a} ».",
        accent="Presque : c'est la bonne forme, mais l'orthographe exacte est « {a} » (attention aux accents). Cela compte comme une erreur.",
        score="Score : {c} sur {n}", streak="Série : {s}",
        best="Meilleure série : {b} · Réussites au total : {c} sur {n} — gardé uniquement dans votre navigateur",
        seeded="Vous vous entraînez sur le verbe « {v} » seulement.", table_link="Voir son tableau complet",
        all_link="S'entraîner sur tous les verbes", empty="Choisissez au moins un temps.",
        session="Type de séance",
        session_practice="Entraînement libre (correction immédiate et répétition espacée)",
        session_exam="Entraînement style examen : 20 questions, 30 secondes par question, correction à la fin seulement",
        speak="Écouter (voix de l'appareil)",
        speak_present="Écouter le présent (voix de l'appareil)",
        mastery_link="Voir ma carte de maîtrise →",
        sr_note="Répétition espacée : chaque réponse fait passer la forme d'une boîte à l'autre (méthode Leitner). Les formes déjà maîtrisées ne sont plus demandées et reviennent seulement à l'échéance : boîte 2 après 2 jours, boîte 3 après 5 jours, boîte 4 après 12 jours ; la boîte 5 signifie « maîtrisée ». Tout reste dans votre navigateur.",
        progress="Question {i} sur {n}", time_left="Temps : {s} s",
        exam_done="Résultat : {c} sur {n}", yours="Votre réponse : « {g} »", no_answer="(sans réponse)",
        promo_title="Quiz de conjugaison",
        promo_txt="Testez ce que les tableaux vous montrent : écrivez les formes au présent et au passé composé, correction immédiate et série gardée dans votre navigateur. Gratuit, sans inscription.",
        promo_btn="S'entraîner →", practise="S'entraîner avec ce verbe →",
        faq=[("D'où viennent les questions du quiz ?", "Des mêmes tableaux que ce site : chaque question prend une forme réelle de la fiche d'un des 500 verbes, donc la bonne réponse est toujours la forme du tableau, jamais une forme inventée."),
             ("Où mon score est-il gardé ?", "Uniquement dans votre navigateur (localStorage) : votre score, votre série en cours et votre meilleure série. Aucun compte, rien n'est envoyé à un serveur."),
             ("Qu'est-ce que la répétition espacée ?", "Chaque forme pratiquée vit dans une boîte de Leitner gardée dans votre navigateur. Réponse juste : la forme monte de boîte et revient plus tard (2, 5 ou 12 jours) ; erreur : retour à la boîte 1. Les formes de la boîte 5 sont retirées comme maîtrisées. Le quiz cesse donc de vous demander ce que vous savez déjà."),
             ("L'entraînement style examen est-il un examen officiel ?", "Non. C'est un entraînement au format examen — 20 questions, un temps par question et la correction à la fin — sans aucune affiliation ni valeur officielle."),
             ("Comment marche la prononciation ?", "Le bouton d'écoute utilise la voix de synthèse de votre propre appareil (celle du navigateur), pas des enregistrements de studio ; c'est pourquoi il est étiqueté « voix de l'appareil »."),
             ("Le quiz est-il gratuit ?", "Oui, comme tout le site : gratuit et sans inscription.")],
    ),
    "pt": dict(
        title="Quiz de conjugação em português | Verb Conjugator",
        desc="Quiz gratuito de conjugação em português: escreva a forma no presente e no pretérito perfeito dos 500 verbos, correção imediata e sequência no navegador.",
        kicker="Modo de prática", h1='Das tabelas para a memória: <span>quiz de conjugação</span>',
        lede="Ver as tabelas ajuda; escrever as formas fixa-as. Este quiz pede-lhe uma forma — verbo, tempo e pessoa — e corrige na hora. As perguntas vêm das mesmas tabelas verificadas deste site: nenhuma forma inventada. É grátis e sem registo.",
        honest="Com honestidade: o quiz treina a escrita das formas, não a conversação nem a audição. A sua pontuação e a sua sequência ficam guardadas apenas neste navegador; mais ninguém as vê.",
        setup="Escolha a sua prática", tenses="Tempos", mode="Verbos",
        mode_all="Regulares e irregulares", mode_reg="Só regulares",
        start="Começar", write_label="Escreva a forma:", placeholder="a sua resposta…",
        check="Verificar", next="Seguinte →",
        correct="Correto!", wrong="Não é essa. A forma correta é «{a}».",
        accent="Quase: a forma é essa, mas a ortografia exata é «{a}» (atenção aos acentos). Conta como erro.",
        score="Pontuação: {c} de {n}", streak="Sequência: {s}",
        best="Melhor sequência: {b} · Acertos no total: {c} de {n} — guardado apenas no seu navegador",
        seeded="Está a praticar apenas o verbo «{v}».", table_link="Ver a tabela completa",
        all_link="Praticar todos os verbos", empty="Escolha pelo menos um tempo.",
        session="Tipo de sessão",
        session_practice="Prática livre (correção imediata e repetição espaçada)",
        session_exam="Prática estilo exame: 20 perguntas, 30 segundos por pergunta e correção só no fim",
        speak="Ouvir (voz do dispositivo)",
        speak_present="Ouvir o presente (voz do dispositivo)",
        mastery_link="Ver o meu mapa de domínio →",
        sr_note="Repetição espaçada: cada resposta move essa forma entre caixas (método de Leitner). As formas que já domina deixam de ser perguntadas e só voltam quando chega a revisão: caixa 2 aos 2 dias, caixa 3 aos 5 dias, caixa 4 aos 12 dias; a caixa 5 é «dominada». Tudo fica guardado apenas no seu navegador.",
        progress="Pergunta {i} de {n}", time_left="Tempo: {s} s",
        exam_done="Resultado: {c} de {n}", yours="A sua resposta: «{g}»", no_answer="(sem resposta)",
        promo_title="Quiz de conjugação",
        promo_txt="Teste o que vê nas tabelas: escreva as formas no presente e no pretérito perfeito, com correção imediata e a sua sequência guardada no navegador. Grátis, sem registo.",
        promo_btn="Praticar agora →", practise="Praticar este verbo no quiz →",
        faq=[("De onde vêm as perguntas do quiz?", "Das mesmas tabelas deste site: cada pergunta usa uma forma real da ficha de um dos 500 verbos, por isso a resposta certa é sempre a forma da tabela, nunca uma inventada."),
             ("Onde fica guardada a minha pontuação?", "Apenas no seu navegador (localStorage): a pontuação, a sequência atual e a melhor sequência. Não há contas nem nada é enviado para um servidor."),
             ("O que é a repetição espaçada?", "Cada forma que pratica vive numa caixa de Leitner guardada no seu navegador. Se acertar, a forma sobe de caixa e demora mais a voltar (2, 5 ou 12 dias); se errar, volta à caixa 1. As formas da caixa 5 são retiradas como dominadas. Assim, o quiz deixa de lhe perguntar o que já sabe."),
             ("A prática estilo exame é um exame oficial?", "Não. É apenas uma prática em formato de exame — 20 perguntas, tempo por pergunta e a correção no fim — sem qualquer afiliação nem validade oficial."),
             ("Como funciona a pronúncia?", "O botão de escuta usa a voz de síntese do seu próprio dispositivo (a do navegador), não gravações de estúdio; por isso é identificado como «voz do dispositivo»."),
             ("O quiz é grátis?", "Sim, como todo o site: grátis e sem registo.")],
    ),
}


MASTERY_PATH = {"es": "progreso", "fr": "progres", "pt": "progresso"}

MASTERY_STRINGS = {
    "es": dict(
        title="Mi mapa de dominio — español | Verb Conjugator",
        desc="Tu mapa de dominio en español: porcentaje de formas dominadas por tiempo, sesiones y racha de días, calculado solo de tu historial del quiz en este navegador.",
        kicker="Tu progreso", h1='Mapa de dominio: <span>español</span>',
        lede="El porcentaje de cada tiempo sale solo de tus respuestas guardadas en este navegador: formas en las cajas 4 y 5 de Leitner entre todas las formas que has intentado en ese tiempo. Sin cuentas y sin inventar nada: si aún no has practicado, el mapa lo dice.",
        empty="Todavía no hay práctica guardada en este navegador. Haz primero el quiz y tu mapa se irá llenando con tus propias respuestas.",
        col_tense="Tiempo", col_pct="% dominado", col_cards="Dominadas / intentadas",
        cell="{m} de {n}", summary="En total: {m} formas dominadas de {n} intentadas",
        sessions="Sesiones: {n}", streak="Racha de días: {s}", back="← Volver al quiz"),
    "fr": dict(
        title="Ma carte de maîtrise — français | Verb Conjugator",
        desc="Votre carte de maîtrise en français : formes maîtrisées par temps, séances et série de jours, calculés uniquement depuis l'historique du quiz de ce navigateur.",
        kicker="Votre progression", h1='Carte de maîtrise : <span>français</span>',
        lede="Le pourcentage de chaque temps vient uniquement de vos réponses gardées dans ce navigateur : formes dans les boîtes 4 et 5 de Leitner, sur toutes les formes essayées à ce temps. Aucun compte, rien d'inventé : sans entraînement, la carte le dit.",
        empty="Aucun entraînement gardé dans ce navigateur pour l'instant. Faites d'abord le quiz : votre carte se remplira avec vos propres réponses.",
        col_tense="Temps", col_pct="% maîtrisé", col_cards="Maîtrisées / essayées",
        cell="{m} sur {n}", summary="Au total : {m} formes maîtrisées sur {n} essayées",
        sessions="Séances : {n}", streak="Série de jours : {s}", back="← Retour au quiz"),
    "pt": dict(
        title="O meu mapa de domínio — português | Verb Conjugator",
        desc="O seu mapa de domínio em português: percentagem de formas dominadas por tempo, sessões e sequência de dias, calculada só do seu histórico do quiz no navegador.",
        kicker="O seu progresso", h1='Mapa de domínio: <span>português</span>',
        lede="A percentagem de cada tempo vem só das suas respostas guardadas neste navegador: formas nas caixas 4 e 5 de Leitner entre todas as formas que tentou nesse tempo. Sem contas e sem inventar nada: se ainda não praticou, o mapa diz isso mesmo.",
        empty="Ainda não há prática guardada neste navegador. Faça primeiro o quiz e o seu mapa vai enchendo com as suas próprias respostas.",
        col_tense="Tempo", col_pct="% dominado", col_cards="Dominadas / tentadas",
        cell="{m} de {n}", summary="No total: {m} formas dominadas de {n} tentadas",
        sessions="Sessões: {n}", streak="Sequência de dias: {s}", back="← Voltar ao quiz"),
}


def mastery_page(lang):
    L = LANGS[lang]
    M = MASTERY_STRINGS[lang]
    path = f"/{lang}/{MASTERY_PATH[lang]}/"
    cfg = {"lang": lang,
           "tenseLabels": {k: L["tense_labels"][k][0] for k in QUIZ_TENSES[lang]},
           "strings": {"empty": M["empty"], "colTense": M["col_tense"], "colPct": M["col_pct"],
                       "colCards": M["col_cards"], "cell": M["cell"], "summary": M["summary"],
                       "sessions": M["sessions"], "streak": M["streak"]}}
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": M["title"],
          "url": BASE + path, "description": M["desc"]}
    body = f"""{header(f"/{lang}/")}
<main>
<p class="small"><a href="/">Home</a> · <a href="/{lang}/">{e(L['native'])}</a> · <a href="/{lang}/quiz/">Quiz</a></p>
<section class="hero">
<p class="kicker">{e(M['kicker'])}</p>
<h1>{M['h1']}</h1>
<p class="lede">{e(M['lede'])}</p>
</section>
<section data-mastery>
<div data-mastery-body><p class="quiz-stats">{e(M['empty'])}</p></div>
<p><a class="btn" href="/{lang}/quiz/">{e(M['back'])}</a></p>
</section>
</main>
<script>window.VCM={json.dumps(cfg, ensure_ascii=False)};</script>
<script src="/assets/js/quiz.js" defer></script>
<script src="/assets/js/mastery.js" defer></script>
{footer({'es': 'Mapa calculado solo de tu historial del quiz en este navegador.',
          'fr': 'Carte calculée uniquement depuis votre historique du quiz dans ce navigateur.',
          'pt': 'Mapa calculado só do seu histórico do quiz neste navegador.'}[lang])}
"""
    return head(M["title"], M["desc"], path, lang, ld,
                alternates=[("es", "/es/progreso/"), ("fr", "/fr/progres/"),
                            ("pt", "/pt/progresso/"), ("x-default", "/")]) + body


def quiz_data(lang):
    """Quiz dataset sliced from the SAME records the verb pages render —
    present indicative + one past tense only, forms copied verbatim."""
    verbs = []
    for rec in DATA[lang]:
        forms = {}
        for key in QUIZ_TENSES[lang]:
            mood, tense = key.split("|", 1)
            forms[key] = rec["tenses"][(mood, tense)]
        verbs.append({"i": rec["infinitive"], "r": bool(rec["regular"]), "f": forms})
    return {"lang": lang, "verbs": verbs}


def quiz_page(lang):
    L = LANGS[lang]
    Q = QUIZ_STRINGS[lang]
    path = f"/{lang}/quiz/"
    tense_boxes = "".join(
        f'<label class="quiz-opt"><input type="checkbox" data-quiz-tense value="{k}" checked> '
        f'{e(L["tense_labels"][k][0])} <span class="en">{e(L["tense_labels"][k][1])}</span></label>'
        for k in QUIZ_TENSES[lang])
    cfg = {"lang": lang, "persons": L["persons"],
           "tenseLabels": {k: L["tense_labels"][k][0] for k in QUIZ_TENSES[lang]}}
    cfg["strings"] = {"correct": Q["correct"], "wrong": Q["wrong"], "accent": Q["accent"],
                      "score": Q["score"], "streak": Q["streak"], "best": Q["best"],
                      "seeded": Q["seeded"], "tableLink": Q["table_link"],
                      "allLink": Q["all_link"], "empty": Q["empty"], "speak": Q["speak"],
                      "progress": Q["progress"], "timeLeft": Q["time_left"],
                      "examDone": Q["exam_done"], "yours": Q["yours"], "noAnswer": Q["no_answer"]}
    ld = [webpage_ld(Q["title"], Q["desc"], path, lang), faq_ld(Q["faq"])]
    body = f"""{header(f"/{lang}/")}
<main>
<p class="small"><a href="/">Home</a> · <a href="/{lang}/">{e(L['native'])}</a></p>
<section class="hero">
<p class="kicker">{e(Q['kicker'])}</p>
<h1>{Q['h1']}</h1>
<p class="lede">{e(Q['lede'])}</p>
<p class="small">{e(Q['honest'])}</p>
</section>
{AD_SLOTS}
<section class="quiz" data-quiz>
<h2>{e(Q['setup'])}</h2>
<p class="quiz-seeded" data-quiz-seeded hidden></p>
<fieldset class="quiz-set"><legend>{e(Q['tenses'])}</legend>{tense_boxes}</fieldset>
<fieldset class="quiz-set"><legend>{e(Q['mode'])}</legend>
<label class="quiz-opt"><input type="radio" name="quiz-mode" value="all" checked> {e(Q['mode_all'])}</label>
<label class="quiz-opt"><input type="radio" name="quiz-mode" value="regular"> {e(Q['mode_reg'])}</label>
</fieldset>
<fieldset class="quiz-set"><legend>{e(Q['session'])}</legend>
<label class="quiz-opt"><input type="radio" name="quiz-session" value="practice" checked> {e(Q['session_practice'])}</label>
<label class="quiz-opt"><input type="radio" name="quiz-session" value="exam"> {e(Q['session_exam'])}</label>
</fieldset>
<button class="btn" data-quiz-start type="button">{e(Q['start'])}</button>
<div data-quiz-play hidden>
<p class="quiz-exam-meta" data-quiz-exam-meta hidden><span data-quiz-progress></span> · <span data-quiz-timer></span></p>
<p class="quiz-prompt"><span class="quiz-verb" data-quiz-verb></span>
<span class="quiz-meta" data-quiz-meta></span></p>
<label class="finder">{e(Q['write_label'])}<input data-quiz-input type="text" placeholder="{e(Q['placeholder'])}" autocomplete="off"></label>
<p class="quiz-feedback" data-quiz-feedback></p>
<button class="btn" data-quiz-check type="button">{e(Q['check'])}</button>
<button class="btn" data-quiz-next type="button" hidden>{e(Q['next'])}</button>
<button class="btn" data-quiz-exam-submit type="button" hidden>{e(Q['next'])}</button>
<button class="speak-btn" data-quiz-speak type="button" hidden><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.6 5.4a9 9 0 0 1 0 13.2"/></svg>{e(Q['speak'])}</button>
<div class="quiz-review" data-quiz-review hidden></div>
</div>
<p class="quiz-stats" data-quiz-stats></p>
<p class="small">{e(Q['sr_note'])}</p>
<p><a href="/{lang}/{MASTERY_PATH[lang]}/">{e(Q['mastery_link'])}</a></p>
</section>
{faq_html(Q['faq']) if lang == 'es' else faq_html_fr_pt(Q['faq'], lang)}
</main>
<script>window.VCQ={json.dumps(cfg, ensure_ascii=False)};</script>
<script src="/assets/js/quiz.js" defer></script>
<script src="/assets/js/speak.js" defer></script>
{footer({'es': 'Preguntas generadas de las mismas tablas verificadas de este sitio. Tu puntuación se guarda solo en tu navegador.',
          'fr': 'Questions générées à partir des mêmes tableaux vérifiés que ce site. Votre score reste dans votre navigateur.',
          'pt': 'Perguntas geradas das mesmas tabelas verificadas deste site. A sua pontuação fica só no seu navegador.'}[lang])}
"""
    return head(Q["title"], Q["desc"], path, lang, ld,
                alternates=[("es", "/es/quiz/"), ("fr", "/fr/quiz/"),
                            ("pt", "/pt/quiz/"), ("x-default", "/")]) + body


# ---------------------------------------------------------------- build
def write(path, content):
    full = os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(content)


def main():
    urls = ["/"]
    write("/index.html", root_home())
    write("/about/index.html", about_page())
    write("/privacy/index.html", privacy_page())
    write("/404.html", not_found())
    urls += ["/about/", "/privacy/"]

    for lang, L in LANGS.items():
        write(f"/{lang}/index.html", lang_home(lang))
        urls.append(f"/{lang}/")
        write(f"/{lang}/{L['dir_word']}/index.html", az_index(lang))
        urls.append(f"/{lang}/{L['dir_word']}/")
        index = []
        for v in DATA[lang]:
            # form-search (deconjugation) index: every simple form of the
            # verb, so "fui" / "suis" / "fiz" find their infinitive.
            seen, forms_idx = set(), []
            for (mood, tense), val in v["tenses"].items():
                if mood == "nonfinite":
                    items = [(k2, v2) for k2, v2 in val.items()]
                else:
                    items = [(tense, val)]
                for tname, forms in items:
                    key = f"{mood}|{tname}" if mood != "nonfinite" else f"nonfinite|{tname}"
                    for pi, f in enumerate(forms if isinstance(forms, list) else [forms]):
                        if not f or " " in f or (f, key) in seen:
                            continue
                        seen.add((f, key))
                        forms_idx.append([f, key, pi])
            index.append({"i": v["infinitive"], "g": GLOSSES[lang][v["infinitive"]],
                          "u": q(verb_url(lang, v["infinitive"])), "f": forms_idx})
        # tense keys repeat tens of thousands of times: ship them once
        keys = sorted({e[1] for v in index for e in v["f"]})
        kpos = {k: n for n, k in enumerate(keys)}
        for v in index:
            v["f"] = [[f, kpos[k], pi] for f, k, pi in v["f"]]
        index = {"keys": keys, "verbs": index}
        write(f"/{lang}/verbs-index.json", json.dumps(index, ensure_ascii=False))
        write(f"/{lang}/quiz/index.html", quiz_page(lang))
        urls.append(f"/{lang}/quiz/")
        write(f"/{lang}/{MASTERY_PATH[lang]}/index.html", mastery_page(lang))
        urls.append(f"/{lang}/{MASTERY_PATH[lang]}/")
        write(f"/{lang}/quiz-data.json", json.dumps(quiz_data(lang), ensure_ascii=False))
        for v in DATA[lang]:
            write(f"/{lang}/{v['infinitive']}/index.html", verb_page(lang, v))
            urls.append(verb_url(lang, v["infinitive"]))
        for x in data_explainers.EXPLAINERS[lang]:
            write(f"/{lang}/{L['tense_dir']}/{x['slug']}/index.html", explainer_page(lang, x))
            urls.append(f"/{lang}/{L['tense_dir']}/{x['slug']}/")

    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"<url><loc>{BASE}{q(u)}</loc><lastmod>{LASTMOD}</lastmod></url>")
    sm.append("</urlset>")
    write("/sitemap.xml", "\n".join(sm))
    write("/robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    counts = {l: len(DATA[l]) for l in LANGS}
    print("pages:", len(urls), "verbs:", counts)


if __name__ == "__main__":
    main()
