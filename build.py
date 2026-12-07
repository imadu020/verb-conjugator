#!/usr/bin/env python3
"""Verb Conjugator — static site generator (fleet pattern).
Data: data/verbs_{es,fr,pt}.json (500 verbs per language, verified tables),
data/glosses.py (hand-written English meanings), data_explainers.py.
Output: plain static HTML, hostable anywhere (Cloudflare Pages)."""
import html
import importlib.util
import json
import os
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://verb-conjugator.pages.dev"
BRAND = "Verb Conjugator"
sys.path.insert(0, os.path.join(ROOT, "tools"))
import paradigms  # noqa: E402
import data_explainers  # noqa: E402


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GLOSSES = _load(os.path.join(ROOT, "data", "glosses.py"), "glosses").GLOSSES

GSC_META = '<meta name="google-site-verification" content="uQ9xg8imZjGIWRIGJfR53kr6HFTTFuTXsKVx3HOzB7U">'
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
def head(title, desc, path, lang_attr="en", extra_ld=None, og_title=None):
    canonical = BASE + q(path)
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
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{e(og_title or title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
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
<a class="brand" href="/"><span class="logo-mark">V</span>Verb<span>Conjugator</span></a>
<nav>{nav}</nav></div></header>
"""


AD_SLOTS = """<div class="ad-slot" data-ad-slot="page-top"></div>"""
AD_BOTTOM = """<div class="ad-slot" data-ad-slot="page-bottom"></div>
<script src="/assets/js/ads.js" defer></script>"""

SISTERS = [
    ("https://word-solver.pages.dev", "#33691E", "W", "Word Solver",
     "Unscramble letters, solve Wordles, win at Scrabble"),
    ("https://times-tables-world.pages.dev", "#00B0FF", "×", "Times Tables World",
     "Multiplication tables 1–20 in five languages"),
    ("https://nomes-brasil.pages.dev", "#009739", "N", "Nomes do Brasil",
     "Brazilian baby names, meanings and real rankings"),
    ("https://cooking-times.pages.dev", "#0277BD", "C", "CookTimes",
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
                               ("Test Arena", "https://test-arena.pages.dev"),
                               ("Result Hub", "https://result-hub.pages.dev"),
                               ("Typing Test Hub", "https://typingtesthub.pages.dev"),
                               ("AniMint", "https://animint.pages.dev")]),
        ("Everyday Tools", [("PriceMyDeal", "https://pricemydeal.pages.dev"),
                            ("CookTimes", "https://cooking-times.pages.dev"),
                            ("Word Solver", "https://word-solver.pages.dev"),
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
                              ("Mehndi Studio", "https://mehndi-studio.pages.dev")]),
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
    if isinstance(forms, list):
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

    titles = {
        "es": (f"Conjugación de {inf} — todos los tiempos | {BRAND}",
               f"Conjugación completa de {inf} ({gloss}): presente, pretérito, subjuntivo, imperativo y todos los tiempos, con las formas irregulares marcadas."),
        "fr": (f"Conjugaison de {inf} — tous les temps | {BRAND}",
               f"Conjugaison complète de {inf} ({gloss}) : présent, passé composé, imparfait, futur, subjonctif, impératif et tous les temps, formes irrégulières signalées."),
        "pt": (f"Conjugação de {inf} — todos os tempos | {BRAND}",
               f"Conjugação completa de {inf} ({gloss}): presente, pretérito perfeito, subjuntivo, imperativo e todos os tempos, com as formas irregulares marcadas."),
    }
    title, desc = titles[lang]

    # answer strip
    cells = []
    for mood, tense, label in L["strip"]:
        forms = rec["tenses"][(mood, tense)]
        cells.append(
            f'<div class="answer-cell"><span class="answer-label">{e(label)}</span>'
            f'<span class="answer-big">{e(forms[2])}</span>'
            f'<span class="answer-sub">{e(L["persons"][0])} {e(forms[0])} · '
            f'{e(L["persons"][3])} {e(forms[3])}</span></div>')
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
        badge = '<span class="badge">Regular</span>'
        reg_txt = {"es": "Este verbo es completamente regular: sigue el patrón de su terminación en todos los tiempos.",
                   "fr": "Ce verbe est entièrement régulier : il suit le modèle de sa terminaison à tous les temps.",
                   "pt": "Este verbo é totalmente regular: segue o padrão da sua terminação em todos os tempos."}[lang]
    else:
        badge = '<span class="badge irr">Irregular</span>'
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
    pres_line = ", ".join(f"{L['persons'][i]} {pres[i]}" for i in range(6))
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

    ld = [{
        "@context": "https://schema.org", "@type": "DefinedTerm",
        "name": inf, "inDefinedTermSet": f"{BASE}/{lang}/",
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
</section>
{AD_SLOTS}
{''.join(sections)}
{legend if n_irr else ''}
<section><h2>{e(rel_title)}</h2><div class="verb-grid">{rel_html}</div>
<p><a href="/{lang}/{L['dir_word']}/">→ {'Todos los verbos' if lang == 'es' else ('Tous les verbes' if lang == 'fr' else 'Todos os verbos')}</a></p></section>
{faq_html(pairs) if lang == 'es' else faq_html_fr_pt(pairs, lang)}
</main>
{footer({'es': 'Tablas generadas a partir de datos abiertos verificados (ver «About & data sources»). Formas según la ortografía actual.',
          'fr': "Tableaux générés à partir de données ouvertes vérifiées (voir « About & data sources »). Orthographe traditionnelle.",
          'pt': 'Tabelas geradas a partir de dados abertos verificados (ver «About & data sources»). Ortografia pós-Acordo Ortográfico.'}[lang])}
"""
    return head(title, desc, path, lang, ld) + body


def faq_html_fr_pt(pairs, lang):
    h2 = "Questions fréquentes" if lang == "fr" else "Perguntas frequentes"
    items = "".join(f"<h3>{e(qq)}</h3><p>{aa}</p>" for qq, aa in pairs)
    return f'<section class="faq"><h2>{h2}</h2>{items}</section>'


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

    if lang == "es":
        title = "Conjugador de verbos en español — todos los tiempos | Verb Conjugator"
        desc = "Conjuga cualquier verbo en español: presente, pretérito, imperfecto, futuro, subjuntivo e imperativo. 500 verbos con tablas completas y las formas irregulares marcadas."
        h1 = "Conjugador de verbos en <span>español</span>"
        lede = "Escribe un infinitivo y obtén su conjugación completa: todos los modos y tiempos, con las formas irregulares marcadas en rojo. 500 verbos con ficha propia y un conjugador de patrones regulares para cualquier otro."
        search_label = "Busca un verbo en español"
        placeholder = "hablar, tener, ser, ir…"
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
        title = "Conjugaison des verbes français — tous les temps | Verb Conjugator"
        desc = "Conjuguez n'importe quel verbe français : présent, passé composé, imparfait, futur, subjonctif, impératif. 500 verbes avec tableaux complets et formes irrégulières signalées."
        h1 = "Conjugaison des verbes <span>français</span>"
        lede = "Tapez un infinitif et obtenez sa conjugaison complète : tous les modes et tous les temps, avec les formes irrégulières signalées en rouge. 500 verbes avec leur page complète, plus un conjugueur de modèles réguliers pour tous les autres."
        search_label = "Cherchez un verbe français"
        placeholder = "parler, être, avoir, aller…"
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
        title = "Conjugação de verbos em português — todos os tempos | Verb Conjugator"
        desc = "Conjugue qualquer verbo em português: presente, pretérito perfeito, imperfeito, futuro, subjuntivo, imperativo e infinitivo pessoal. 500 verbos com tabelas completas e formas irregulares marcadas."
        h1 = "Conjugação de verbos em <span>português</span>"
        lede = "Escreva um infinitivo e veja a conjugação completa: todos os modos e tempos — incluindo o infinitivo pessoal — com as formas irregulares marcadas a vermelho. 500 verbos com ficha completa e um conjugador de padrões regulares para qualquer outro."
        search_label = "Procure um verbo em português"
        placeholder = "falar, fazer, ser, ir…"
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
               ("Comment repérer une forme irrégulière ?", "Les formes qui s'écartent du modèle régulier sont en rouge avec ● dans chaque tableau, et chaque fiche porte la mention « Regular » ou « Irregular »."),
               ("Le passé simple est-il inclus ?", "Oui, pour les 500 verbes : présent, imparfait, passé simple, futur, conditionnel, subjonctif, impératif et tous les temps composés.")],
        "pt": [("Quantos verbos posso conjugar aqui?", "500 verbos com ficha completa — os mais usados e procurados do português — e qualquer verbo regular com o conjugador de padrões desta página."),
               ("Como sei se uma forma é irregular?", "As formas fora do padrão regular aparecem a vermelho com ● em cada tabela, e cada ficha traz a etiqueta «Regular» ou «Irregular»."),
               ("A conjugação é a do Brasil ou a de Portugal?", "As tabelas trazem as seis pessoas completas (eu, tu, ele/você, nós, vós, eles/vocês) na ortografia pós-Acordo Ortográfico — a mesma base serve os dois lados do Atlântico.")],
    }[lang]

    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": BASE + path,
          "description": desc}
    body = f"""{header(f"/{lang}/")}
<main>
<section class="hero">
<p class="kicker">{e(L['native'])}</p>
<h1>{h1}</h1>
<p class="lede">{lede}</p>
<div data-search="{lang}" data-nomatch="{e(nomatch)}">
<label class="finder">{e(search_label)}<input type="text" placeholder="{e(placeholder)}" autocomplete="off"></label>
<div class="search-results" data-results></div>
<p class="dict-status" data-status></p>
</div>
</section>
<section><h2>{e(top_title)}</h2><div class="verb-grid">{grid}</div>
<p><a href="/{lang}/{L['dir_word']}/">{e(all_link)}</a></p></section>
{AD_SLOTS}
<section><h2>{e(expl_title)}</h2><div class="cards">{cards}</div></section>
{tool}
{faq_html(faq_pairs) if lang == 'es' else faq_html_fr_pt(faq_pairs, lang)}
</main>
<script src="/assets/js/search.js" defer></script>
{footer({'es': '500 verbos con tablas completas verificadas a partir de datos abiertos. Ortografía actual; paradigma con tú/vosotros.',
          'fr': '500 verbes avec tableaux complets vérifiés à partir de données ouvertes. Orthographe traditionnelle.',
          'pt': '500 verbos com tabelas completas verificadas a partir de dados abertos. Ortografia pós-Acordo Ortográfico.'}[lang])}
"""
    return head(title, desc, path, lang, ld) + body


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
    titles = {"es": ("Todos los verbos en español — A a la Z", "Los 500 verbos en español con ficha completa, ordenados de la A a la Z."),
              "fr": ("Tous les verbes français — de A à Z", "Les 500 verbes français avec page complète, classés de A à Z."),
              "pt": ("Todos os verbos em português — de A a Z", "Os 500 verbos em português com ficha completa, ordenados de A a Z.")}
    title, desc = titles[lang]
    h1 = {"es": "Todos los verbos en <span>español</span>", "fr": "Tous les verbes <span>français</span>",
          "pt": "Todos os verbos em <span>português</span>"}[lang]
    body = f"""{header(f"/{lang}/")}
<main>
<p class="small"><a href="/">Home</a> · <a href="/{lang}/">{e(L['native'])}</a></p>
<section class="hero"><h1>{h1}</h1><p class="lede">{e(desc)}</p></section>
{''.join(blocks)}
</main>
{footer('')}
"""
    return head(title, desc, f"/{lang}/{L['dir_word']}/", lang) + body


# ---------------------------------------------------------------- explainer
def explainer_page(lang, x):
    L = LANGS[lang]
    path = f"/{lang}/{L['tense_dir']}/{x['slug']}/"
    title = f"{x['title']} — {L['native']} | {BRAND}"
    desc = x["use"][:155]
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
</main>
{footer('')}
"""
    return head(title, desc, path, lang) + body


# ---------------------------------------------------------------- root home
def root_home():
    title = "Verb Conjugator — Spanish, French & Portuguese conjugations | Verb Conjugator"
    desc = ("Conjugate any verb in Spanish, French and Portuguese: full tables for every tense and mood, "
            "irregular forms highlighted, 500 verbs per language plus a regular-pattern conjugator for the rest.")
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
        ("What if my verb has no page?", "Each language has 500 full verb pages. For any other regular verb, the language homepages include a regular-pattern conjugator that builds the full table instantly — clearly labelled as the regular pattern."),
    ]
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": BASE + "/",
          "description": desc}
    body = f"""{header("/")}
<main>
<section class="hero">
<p class="kicker">Spanish · French · Portuguese</p>
<h1>Every verb. Every tense. <span>One page.</span></h1>
<p class="lede">Full conjugation tables for the 500 most-used verbs in Spanish, French and Portuguese —
indicative, subjunctive, conditional, imperative and the non-finite forms — with every irregular form
highlighted, plus a regular-pattern conjugator for any other verb.</p>
<div class="lang-cards">{lang_cards}</div>
</section>
<section><h2>The famous irregulars</h2><div class="verb-grid">{fgrid}</div></section>
{AD_SLOTS}
<section><h2>How it works</h2>
<div class="steps">
<div class="step"><strong>1 · Pick your language</strong>Spanish, French or Portuguese — each with its own native interface and its own 500-verb library.</div>
<div class="step"><strong>2 · Search the infinitive</strong>Accent-insensitive search: “etre” finds être, “oir” finds oír.</div>
<div class="step"><strong>3 · Read the whole table</strong>Every mood and tense on one page. Forms that break the regular pattern are marked in red.</div>
</div></section>
{faq_html(pairs)}
</main>
{footer("Tables generated from open, verified conjugation data — sources and licences on the About page.")}
"""
    return head(title, desc, "/", "en", ld) + body


def about_page():
    title = "About & data sources | Verb Conjugator"
    desc = "How Verb Conjugator's tables are built: open conjugation datasets, licences, cross-checks and orthography choices."
    body = f"""{header("/about/")}
<main>
<section class="hero"><h1>About <span>Verb Conjugator</span></h1>
<p class="lede">Verb Conjugator gives the full conjugation of the 500 most-used verbs in Spanish, French and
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
    return head(title, desc, "/about/", "en") + body


def privacy_page():
    title = "Privacy | Verb Conjugator"
    desc = "Verb Conjugator privacy: no accounts, no sign-up, conjugation tables generated from open data."
    body = f"""{header()}
<main>
<section class="hero"><h1>Privacy</h1></section>
<section><h2>The short version</h2>
<p>Verb Conjugator has no accounts and no sign-up. We do not ask for your name, email or any personal
information, and the conjugation tools run entirely in your browser.</p></section>
<section><h2>What is stored</h2>
<ul class="notes">
<li>Nothing about your searches is sent to us: the verb index loads once from this same site and searching happens on your device.</li>
<li>Standard server logs (page requested, browser type, approximate region) may be kept by our hosting provider for security and statistics.</li>
<li>When advertising is enabled on this site, the ad network may use cookies to measure and personalise ads, as described in its own policy.</li>
</ul></section>
<section><h2>Contact</h2>
<p>Verb Conjugator is part of the WebMint family of free tools: <a href="https://webmintpk.pages.dev">webmintpk.pages.dev</a>.</p></section>
</main>
{footer("")}
"""
    return head(title, desc, "/privacy/", "en") + body


def not_found():
    body = f"""{header()}
<main>
<section class="hero"><h1>Page not found</h1>
<p class="lede">That page does not exist. Pick a language to start conjugating:
<a href="/es/">Español</a> · <a href="/fr/">Français</a> · <a href="/pt/">Português</a>.</p></section>
</main>
{footer("")}
"""
    return head("404 — Verb Conjugator", "Page not found.", "/404.html", "en") + body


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
        index = [{"i": v["infinitive"], "g": GLOSSES[lang][v["infinitive"]],
                  "u": q(verb_url(lang, v["infinitive"]))} for v in DATA[lang]]
        write(f"/{lang}/verbs-index.json", json.dumps(index, ensure_ascii=False))
        for v in DATA[lang]:
            write(f"/{lang}/{v['infinitive']}/index.html", verb_page(lang, v))
            urls.append(verb_url(lang, v["infinitive"]))
        for x in data_explainers.EXPLAINERS[lang]:
            write(f"/{lang}/{L['tense_dir']}/{x['slug']}/index.html", explainer_page(lang, x))
            urls.append(f"/{lang}/{L['tense_dir']}/{x['slug']}/")

    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"<url><loc>{BASE}{q(u)}</loc></url>")
    sm.append("</urlset>")
    write("/sitemap.xml", "\n".join(sm))
    write("/robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    counts = {l: len(DATA[l]) for l in LANGS}
    print("pages:", len(urls), "verbs:", counts)


if __name__ == "__main__":
    main()
