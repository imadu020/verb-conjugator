#!/usr/bin/env python3
"""Extract the shipped conjugation dataset for Verb Conjugator.

Pipeline (run once, output vendored as data/verbs_{es,fr,pt}.json):
  1. Verb inventory + conjugations from verbecc 2.1.0 (LGPL-3.0) — its data
     derives from the Verbiste project (French) and the verbecc project's own
     ES/PT datasets, themselves built from Wiktionary conjugation tables.
  2. Ranking: OpenSubtitles word-frequency lists (via hermitdave/
     FrequencyWords) intersected with the inventory; a hand list of the most
     common verbs per language is force-included. Top 500 per language ship.
  3. Normalisation to the canonical 6-person tables used by every reference
     conjugator (Spain + Latin America for ES: vosotros kept, vos dropped;
     PT keeps tu/vós; FR keeps je/tu/il/nous/vous/ils).
  4. Modern-orthography fixes for PT (post-Acordo: vêem -> veem etc.).
  5. Irregular flags: a form is flagged when it differs from the regular
     paradigm for the verb's ending group (tools/paradigms.py).

Requires: pip install verbecc  (build.py itself needs no dependencies —
the JSON produced here is the shipped dataset.)
Frequency files: FREQ_DIR env or ~/vc-scratch/freq_{lang}.txt.
"""
import json, logging, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paradigms import REGULAR, fr_group  # noqa: E402

logging.disable(logging.CRITICAL)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FREQ_DIR = os.environ.get("FREQ_DIR", os.path.expanduser("~/vc-scratch"))
TARGET = 500

MUST = {
    "es": """ser estar haber tener hacer ir ver saber poder decir querer llegar pasar deber poner
    parecer quedar creer hablar llevar dejar seguir encontrar llamar venir pensar salir volver
    tomar conocer vivir sentir tratar mirar contar empezar esperar buscar existir entrar trabajar
    escribir perder producir ocurrir entender pedir recibir recordar terminar permitir aparecer
    conseguir comenzar servir sacar necesitar mantener resultar leer caer cambiar presentar crear
    abrir considerar oír acabar convertir escuchar cumplir levantar ayudar dar pagar jugar cerrar
    comer beber aprender comprender correr responder preguntar estudiar comprar vender dormir
    morir reír elegir medir repetir mentir divertirse sentarse acostarse levantarse despertarse
    acordarse casarse quejarse ducharse bañarse lavarse llamarse sentirse vestirse divertir
    mostrar costar volver contar probar recordar volar soñar encontrar""".split(),
    "fr": """être avoir faire dire aller voir savoir pouvoir vouloir venir devoir prendre trouver
    donner passer demander tenir sembler laisser entendre répondre rendre connaître apparaître
    sentir arriver servir suivre écrire recevoir rire vivre partir ouvrir mettre porter parler
    montrer essayer continuer penser aider jouer regarder aimer utiliser écouter travailler
    appeler chercher rester manger boire dormir lire courir choisir finir attendre perdre vendre
    descendre monter tomber retourner rentrer sortir entrer lever coucher laver habiller lever
    rappeler appeler jeter payer essayer nettoyer envoyer acheter lever peser espérer répéter
    préférer célébrer créer passer manquer tourner demander exister sembler paraître devenir
    revenir tenir obtenir souffrir offrir découvrir couvrir recueillir accueillir""".split(),
    "pt": """ser estar ter haver fazer ir ver saber poder dizer querer chegar passar dever pôr
    parecer ficar crer falar levar deixar seguir encontrar chamar vir pensar sair voltar tomar
    conhecer viver sentir tratar olhar contar começar esperar buscar existir entrar trabalhar
    escrever perder produzir ocorrer entender pedir receber lembrar terminar permitir aparecer
    conseguir servir tirar precisar manter resultar ler cair mudar apresentar criar abrir
    considerar ouvir acabar comer beber dormir morrer rir dar pagar jogar fechar correr aprender
    compreender responder perguntar estudar comprar vender escolher trazer pôr dar deitar levantar
    acordar lembrar esquecer gostar precisar morar jogar trabalhar""".split(),
}
# reflexive infinitives in the ES must list are wanted as separate pages only
# if verbecc conjugates them cleanly; they are handled by the generic path.
EXCLUDE = {
    "es": {"follar", "joder", "cagar", "mear", "placer"},
    "fr": {"falloir", "pleuvoir", "neiger", "foutre", "baiser", "enfuir", "sucer",
           "chier", "pisser", "péter", "carter", "harper", "rocher", "palmer", "piper"},
    "pt": {"foder", "cagar", "mijar", "prazer", "nuclear"},
}

PT_ORTHO = {"vêem": "veem", "lêem": "leem", "crêem": "creem", "dêem": "deem"}


def pt_ortho(form):
    return " ".join(PT_ORTHO.get(tok, tok) for tok in form.split(" "))


# ------------------------------------------------------------ person picking
def pick(entries, pr, want_g="m"):
    """Pick the canonical entry for a pronoun from verbecc's entry list."""
    cands = [e for e in entries if e.get("pr") == pr]
    if not cands:
        return None
    for e in cands:
        if e.get("g") == want_g:
            return e["c"][0]
    for e in cands:
        if "g" not in e:
            return e["c"][0]
    return cands[0]["c"][0]


def strip_pr(form, pr):
    if form.startswith(pr + " "):
        return form[len(pr) + 1:]
    return form


# ------------------------------------------------------------ ES
ES_ROWS = [("yo", "m"), ("tú", None), ("él", "m"), ("nosotros", None), ("vosotros", None), ("ellos", "m")]
ES_IMP_ROWS = [("tú", None), ("él", "m"), ("nosotros", None), ("vosotros", None), ("ellos", "m")]
ES_MAP = {
    ("indicativo", "presente"): ("indicativo", "presente"),
    ("indicativo", "imperfecto"): ("indicativo", "pretérito-imperfecto"),
    ("indicativo", "preterito"): ("indicativo", "pretérito-perfecto-simple"),
    ("indicativo", "futuro"): ("indicativo", "futuro"),
    ("indicativo", "perfecto"): ("indicativo", "pretérito-perfecto-compuesto"),
    ("indicativo", "pluscuamperfecto"): ("indicativo", "pretérito-pluscuamperfecto"),
    ("indicativo", "futuro_perfecto"): ("indicativo", "futuro-perfecto"),
    ("indicativo", "anterior"): ("indicativo", "pretérito-anterior"),
    ("condicional", "simple"): ("condicional", "presente"),
    ("condicional", "perfecto"): ("condicional", "perfecto"),
    ("subjuntivo", "presente"): ("subjuntivo", "presente"),
    ("subjuntivo", "imperfecto_ra"): ("subjuntivo", "pretérito-imperfecto-1"),
    ("subjuntivo", "imperfecto_se"): ("subjuntivo", "pretérito-imperfecto-2"),
    ("subjuntivo", "futuro"): ("subjuntivo", "futuro"),
    ("subjuntivo", "perfecto"): ("subjuntivo", "pretérito-perfecto"),
    ("subjuntivo", "pluscuamperfecto_ra"): ("subjuntivo", "pretérito-pluscuamperfecto-1"),
    ("subjuntivo", "pluscuamperfecto_se"): ("subjuntivo", "pretérito-pluscuamperfecto-2"),
    ("subjuntivo", "futuro_perfecto"): ("subjuntivo", "futuro-perfecto"),
}


def norm_es(d):
    moods = d["moods"]
    out = {}
    for (mood, tense), (vm, vt) in ES_MAP.items():
        entries = moods[vm][vt]
        forms = []
        for pr, g in ES_ROWS:
            f = pick(entries, pr, g or "m")
            if f is None:
                return None
            forms.append(strip_pr(f, pr))
        out[f"{mood}|{tense}"] = forms
    for tense in ("afirmativo", "negativo"):
        entries = moods["imperativo"][tense]
        forms = []
        for pr, g in ES_IMP_ROWS:
            f = pick(entries, pr, g or "m")
            if f is None:
                return None
            forms.append(f)
        out[f"imperativo|{tense}"] = forms
    inf = moods["infinitivo"]["infinitivo"][0]["c"][0]
    ger = moods["gerundio"]["gerundio"][0]["c"][0]
    part = moods["participo"]["participo"][0]["c"][0]
    out["nonfinite|infinitivo"] = inf
    out["nonfinite|infinitivo_compuesto"] = "haber " + part
    out["nonfinite|gerundio"] = ger
    out["nonfinite|gerundio_compuesto"] = "habiendo " + part
    out["nonfinite|participio"] = part
    return out


# ------------------------------------------------------------ FR
FR_ROWS = [("je", None), ("tu", None), ("il", "m"), ("nous", None), ("vous", None), ("ils", "m")]
FR_MAP = {
    ("indicatif", "present"): ("indicatif", "présent"),
    ("indicatif", "imparfait"): ("indicatif", "imparfait"),
    ("indicatif", "passe_simple"): ("indicatif", "passé-simple"),
    ("indicatif", "futur"): ("indicatif", "futur-simple"),
    ("indicatif", "passe_compose"): ("indicatif", "passé-composé"),
    ("indicatif", "plus_que_parfait"): ("indicatif", "plus-que-parfait"),
    ("indicatif", "passe_anterieur"): ("indicatif", "passé-antérieur"),
    ("indicatif", "futur_anterieur"): ("indicatif", "futur-antérieur"),
    ("conditionnel", "present"): ("conditionnel", "présent"),
    ("conditionnel", "passe"): ("conditionnel", "passé"),
    ("subjonctif", "present"): ("subjonctif", "présent"),
    ("subjonctif", "imparfait"): ("subjonctif", "imparfait"),
    ("subjonctif", "passe"): ("subjonctif", "passé"),
    ("subjonctif", "plus_que_parfait"): ("subjonctif", "plus-que-parfait"),
}
FR_PR_STRIP = re.compile(r"^(?:que\s+|qu['’])?(je\s+|j['’]|tu\s+|il\s+|nous\s+|vous\s+|ils\s+)")


def fr_strip(form):
    return FR_PR_STRIP.sub("", form, count=1)


def norm_fr(d):
    moods = d["moods"]
    out = {}
    for (mood, tense), (vm, vt) in FR_MAP.items():
        entries = moods[vm][vt]
        forms = []
        for pr, g in FR_ROWS:
            f = pick(entries, pr, g or "m")
            if f is None:
                return None
            forms.append(fr_strip(f))
        out[f"{mood}|{tense}"] = forms
    for tense, vt in (("present", "imperatif-présent"), ("passe", "imperatif-passé")):
        entries = moods.get("imperatif", {}).get(vt)
        if not entries:
            out[f"imperatif|{tense}"] = None  # e.g. pouvoir has no imperative
            continue
        forms = []
        ok = True
        for pr in ("tu", "nous", "vous"):
            f = pick(entries, pr)
            if f is None:
                ok = False
                break
            forms.append(f)
        out[f"imperatif|{tense}"] = forms if ok else None
    inf = moods["infinitif"]["infinitif-présent"][0]["c"][0]
    ppr = moods["participe"]["participe-présent"][0]["c"][0]
    pp_entries = moods["participe"]["participe-passé"]
    pp = {}
    for e in pp_entries:
        pp[(e.get("g"), e.get("n"))] = e["c"][0]
    base_pp = pp.get(("m", "s"))
    if base_pp is None:
        return None
    # invariable participles (été, eu, ...) ship a single entry: fill all four
    pp_list = [pp.get(k, base_pp) for k in (("m", "s"), ("m", "p"), ("f", "s"), ("f", "p"))]
    # auxiliary from passé composé, je-row: "suis allé" / "ai parlé"
    pc = out["indicatif|passe_compose"][0]
    aux = "être" if pc.split(" ")[0] in ("suis",) else "avoir"
    out["nonfinite|infinitif"] = inf
    out["nonfinite|infinitif_passe"] = aux + " " + pp_list[0]
    out["nonfinite|participe_present"] = ppr
    out["nonfinite|participe_passe"] = pp_list
    out["nonfinite|gerondif"] = "en " + ppr
    out["_aux"] = aux
    return out


# ------------------------------------------------------------ PT
PT_ROWS = [("eu", None), ("tu", None), ("ele", "m"), ("nós", None), ("vós", None), ("eles", "m")]
PT_MAP = {
    ("indicativo", "presente"): ("indicativo", "presente"),
    ("indicativo", "imperfeito"): ("indicativo", "pretérito-imperfeito"),
    ("indicativo", "perfeito"): ("indicativo", "pretérito-perfeito"),
    ("indicativo", "mais_que_perfeito"): ("indicativo", "pretérito-mais-que-perfeito"),
    ("indicativo", "futuro"): ("indicativo", "futuro-do-presente"),
    ("indicativo", "perfeito_composto"): ("indicativo", "pretérito-perfeito-composto"),
    ("indicativo", "mq_perfeito_composto"): ("indicativo", "pretérito-mais-que-perfeito-composto"),
    ("indicativo", "futuro_composto"): ("indicativo", "futuro-do-presente-composto"),
    ("condicional", "presente"): ("condicional", "futuro-do-pretérito"),
    ("condicional", "composto"): ("condicional", "futuro-do-pretérito-composto"),
    ("subjuntivo", "presente"): ("subjuntivo", "presente"),
    ("subjuntivo", "imperfeito"): ("subjuntivo", "pretérito-imperfeito"),
    ("subjuntivo", "futuro"): ("subjuntivo", "futuro"),
    ("subjuntivo", "perfeito"): ("subjuntivo", "pretérito-perfeito"),
    ("subjuntivo", "mais_que_perfeito"): ("subjuntivo", "pretérito-mais-que-perfeito"),
    ("subjuntivo", "futuro_composto"): ("subjuntivo", "futuro-composto"),
}
PT_IMP_ROWS = ["tu", "você", "nós", "vós", "vocês"]


def pt_strip(form, pr):
    for prefix in ("que ", "se ", "quando "):
        if form.startswith(prefix):
            form = form[len(prefix):]
            break
    return strip_pr(form, pr)


def norm_pt(d):
    moods = d["moods"]
    out = {}
    for (mood, tense), (vm, vt) in PT_MAP.items():
        entries = moods[vm][vt]
        forms = []
        for pr, g in PT_ROWS:
            f = pick(entries, pr, g or "m")
            if f is None:
                return None
            forms.append(pt_ortho(pt_strip(f, pr)))
        out[f"{mood}|{tense}"] = forms
    # Brazilian nós forms of -ar verbs: verbecc's data is unreliable here —
    # European "falámos", truncated stems ("pens", "come") and outright
    # garbage ("bus)", "mBr)") all appear in the pretérito perfeito cell,
    # and "vor)" in voar's present. In reality the nós form of every -ar
    # verb is stem + "amos" in BOTH tenses (Brazilian spelling), with the
    # only perfeito exceptions dar -> demos and estar -> estivemos.
    # Rebuild both cells deterministically.
    inf_now = moods["infinitivo"]["infinitivo"][0]["c"][0]
    if inf_now.endswith("ar"):
        stem_now = inf_now[:-2]
        pres = out.get("indicativo|presente")
        if pres:
            pres[3] = stem_now + "amos"
        perf = out.get("indicativo|perfeito")
        if perf and inf_now not in ("dar", "estar"):
            perf[3] = stem_now + "amos"
    for tense in ("afirmativo", "negativo"):
        entries = moods["imperativo"][tense]
        forms = []
        for pr in PT_IMP_ROWS:
            f = pick(entries, pr)
            if f is None or f.strip() == "-":
                return None
            if f.endswith(" " + pr):
                f = f[: -(len(pr) + 1)]
            forms.append(pt_ortho(f))
        out[f"imperativo|{tense}"] = forms
    inf = moods["infinitivo"]["infinitivo"][0]["c"][0]
    ger = moods["gerúndio"]["gerúndio"][0]["c"][0]
    part = moods["particípio"]["particípio"][0]["c"][0]
    out["nonfinite|infinitivo"] = pt_ortho(inf)
    out["nonfinite|infinitivo_compuesto"] = "ter " + pt_ortho(part)
    out["nonfinite|gerundio"] = pt_ortho(ger)
    out["nonfinite|participio"] = pt_ortho(part)
    pers_map = {}
    for e in moods["infinitivo"]["infinitivo-pessoal-presente"]:
        pr = e.get("pr")
        if pr not in ("eu", "tu", "ele", "nós", "vós", "eles"):
            continue  # drop ela / você / vocês rows — canonical table has six
        f = e["c"][0]
        if f.startswith("por "):
            f = f[4:]
        if f.endswith(" " + pr):
            f = f[: -(len(pr) + 1)]
        pers_map[pr] = pt_ortho(f)
    order = ["eu", "tu", "ele", "nós", "vós", "eles"]
    if any(p not in pers_map for p in order):
        return None
    pers = [pers_map[p] for p in order]
    out["nonfinite|infinitivo_pessoal"] = pers
    return out


NORM = {"es": norm_es, "fr": norm_fr, "pt": norm_pt}

# Hand-verified corrections where verbecc's data departs from the standard
# reference tables (each checked against the goldens in tests/golden_check.py):
#  - ES haber: verbecc gives the existential "hay" for 3rd person; the
#    personal/auxiliary paradigm in every reference table is "ha".
#  - PT ir: verbecc gives nós "imos" / vós "vades" in the present indicative;
#    the standard forms are "vamos" / "ides" (cf. conjugacao.com.br).
OVERRIDES = {
    ("es", "haber", "indicativo|presente"): ["he", "has", "ha", "hemos", "habéis", "han"],
    ("pt", "ir", "indicativo|presente"): ["vou", "vais", "vai", "vamos", "ides", "vão"],
    # ES valer: imperative tú is "vale" in the RAE / SpanishDict tables;
    # verbecc gives the rare variant "val".
    ("es", "valer", "imperativo|afirmativo"): ["vale", "valga", "valgamos", "valed", "valgan"],
    # PT doer: present eu is "doo" (modern spelling of old "dôo");
    # verbecc drops the second o.
    ("pt", "doer", "indicativo|presente"): ["doo", "dóis", "dói", "doemos", "doeis", "doem"],
    # PT voer/voar: verbecc's eu present cell for voar is the garbage
    # string "vor)"; the form is "voo".
    ("pt", "voar", "indicativo|presente"): ["voo", "voas", "voa", "voamos", "voais", "voam"],
}


def irregular_flags(lang, inf, forms):
    """Diff shipped forms against the regular paradigm for the ending group."""
    aux = forms.pop("_aux", "avoir") if lang == "fr" else "avoir"
    if lang == "es":
        if not re.search(r"(ar|er|ir)$", inf):
            reg = {}
        else:
            reg = REGULAR["es"](inf)
    elif lang == "pt":
        if not re.search(r"(ar|er|ir)$", inf):
            reg = {}
        else:
            reg = REGULAR["pt"](inf)
    else:
        reg = REGULAR["fr"](inf, aux=aux)
    regmap = {f"{m}|{t}": v for (m, t), v in reg.items()}
    flags = {}
    any_irr = False
    for key, val in forms.items():
        if val is None:
            continue
        ref = regmap.get(key)
        if ref is None:
            continue
        if isinstance(val, list):
            fl = []
            for i, f in enumerate(val):
                r = ref[i] if i < len(ref) else None
                b = (r is not None and f != r)
                fl.append(b)
                any_irr = any_irr or b
            flags[key] = fl
        else:
            b = (val != ref)
            flags[key] = b
            any_irr = any_irr or b
    return flags, any_irr, aux


def load_freq(lang):
    path = os.path.join(FREQ_DIR, f"freq_{lang}.txt")
    rank = {}
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            w = line.split(" ")[0].strip()
            if w and w not in rank:
                rank[w] = i
    return rank


def select_verbs(lang, inventory, freq):
    inv = set(inventory)
    must = []
    seen = set()
    for v in MUST[lang]:
        if v in seen:
            continue
        seen.add(v)
        if v in inv and v not in EXCLUDE[lang]:
            must.append(v)
    must.sort(key=lambda v: freq.get(v, 10**9))
    rest = [v for v in inv
            if v not in seen and v in freq and v not in EXCLUDE[lang]
            and " " not in v and "-" not in v and len(v) <= 22
            and not (lang == "es" and v.endswith("se"))]
    rest.sort(key=lambda v: freq[v])
    picked = must + [v for v in rest if v not in must]
    return picked[:TARGET + 25]  # headroom: extraction failures are backfilled


def main():
    from verbecc import CompleteConjugator
    for lang in ("es", "fr", "pt"):
        cg = CompleteConjugator(lang)
        verb_objs = cg.get_verbs()
        inventory = [v.infinitive for v in verb_objs]
        impersonal = {v.infinitive for v in verb_objs if getattr(v, "impersonal", False)}
        EXCLUDE[lang] |= impersonal
        freq = load_freq(lang)
        picked = select_verbs(lang, inventory, freq)
        print(f"{lang}: inventory {len(inventory)}, picked {len(picked)}")
        verbs = []
        skipped = []
        for inf in picked:
            source = "verbecc"
            try:
                d = json.loads(cg.conjugate(inf).to_json())
                forms = NORM[lang](d)
            except Exception as e:  # noqa: BLE001
                forms = None
                skipped.append((inf, "verbecc: " + str(e)[:80]))
            if forms is None and lang == "es" and re.search(r"(ar|er|ir)$", inf):
                # verbecc 2.1.0 crashes on a few regular verbs (pasar,
                # resultar, suceder — IndexError in its ES inflector).
                # Fall back to the regular paradigm; tools/crosscheck.py
                # verifies these against mlconjug3 like every other verb.
                reg = REGULAR["es"](inf)
                forms = {f"{m}|{t}": v for (m, t), v in reg.items()}
                source = "regular-fallback"
            if forms is None:
                skipped.append((inf, "normalisation failed"))
                continue
            for (ol, oi, ok), oval in OVERRIDES.items():
                if ol == lang and oi == inf and ok in forms:
                    forms[ok] = oval
            flags, any_irr, aux = irregular_flags(lang, inf, forms)
            rec = {"inf": inf, "forms": forms, "irr": flags, "regular": not any_irr,
                   "source": source}
            if lang == "fr":
                rec["aux"] = aux
                rec["group"] = fr_group(inf)
            else:
                rec["group"] = inf[-2:] if re.search(r"(ar|er|ir)$", inf) else "?"
            verbs.append(rec)
            if len(verbs) >= TARGET:
                break
        print(f"{lang}: extracted {len(verbs)}, skipped {len(skipped)}: {skipped[:8]}")
        out_path = os.path.join(ROOT, "data", f"verbs_{lang}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump({"lang": lang, "verbs": verbs}, f, ensure_ascii=False, indent=1)
        print(f"{lang}: wrote {out_path}")


if __name__ == "__main__":
    main()
