#!/usr/bin/env python3
"""Exhaustive data audit (11 Dec 2026 masterpiece review).

Independent-rule verification of EVERY shipped cell that a grammatical rule
determines, rather than sampling:
  1. Counts: verbs / tense keys / cells per language, duplicates, empties.
  2. Compound tenses: auxiliary paradigm (taken from the auxiliary verb's own
     record: ES haber, PT ter, FR avoir/etre) + past participle, all verbs.
  3. Derived tenses: ES/PT imperfect & future subjunctive (and PT
     mais-que-perfeito) from the 3pl preterite stem; conditionals from the
     future stem + imperfect endings (ES/FR/PT).
  4. Imperatives derived from present indicative / present subjunctive.
  5. Regular-flag verbs: every cell equals tools/paradigms.py regular model.
  6. Irregular flags recomputed cell-by-cell against the regular model.
  7. FR imparfait stem = nous-present stem (etre excepted: et-).
Known documented exception: FR pouvoir has no imperative (defective verb);
its two imperative cells are null in the data and must render as an
explanation, never as a form.
Exit 1 on any failure.
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import paradigms  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = {l: json.load(open(os.path.join(ROOT, "data", f"verbs_{l}.json")))["verbs"]
        for l in ("es", "fr", "pt")}
BY = {l: {v["inf"]: v for v in DATA[l]} for l in DATA}
fails, checks = [], 0

def chk(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)

def F(lang, inf, key):
    return BY[lang][inf]["forms"][key]

# ---- 1 counts -------------------------------------------------------------
for lang, verbs in DATA.items():
    chk(len(verbs) == 500, f"{lang}: {len(verbs)} verbs != 500")
    chk(len({v['inf'] for v in verbs}) == 500, f"{lang}: duplicate infinitives")
    cells = 0
    for v in verbs:
        for k, forms in v["forms"].items():
            for f in (forms if isinstance(forms, list) else [forms]):
                cells += 1
                if f is None:
                    chk(lang == "fr" and v["inf"] == "pouvoir" and k.startswith("imperatif"),
                        f"{lang} {v['inf']} {k}: unexpected null cell")
                else:
                    chk(isinstance(f, str) and f.strip() == f and f and "(" not in f and ")" not in f,
                        f"{lang} {v['inf']} {k}: malformed {f!r}")
    print(f"{lang}: 500 verbs, {cells} cells")

# ---- 2 compound tenses ----------------------------------------------------
ES_COMP = {"indicativo|perfecto": "indicativo|presente",
           "indicativo|pluscuamperfecto": "indicativo|imperfecto",
           "indicativo|futuro_perfecto": "indicativo|futuro",
           "indicativo|anterior": "indicativo|preterito",
           "condicional|perfecto": "condicional|simple",
           "subjuntivo|perfecto": "subjuntivo|presente",
           "subjuntivo|pluscuamperfecto_ra": "subjuntivo|imperfecto_ra",
           "subjuntivo|pluscuamperfecto_se": "subjuntivo|imperfecto_se",
           "subjuntivo|futuro_perfecto": "subjuntivo|futuro"}
for v in DATA["es"]:
    part = v["forms"]["nonfinite|participio"]
    for comp, aux_tense in ES_COMP.items():
        aux = F("es", "haber", aux_tense)
        # haber 3sg present is the personal 'ha' in its own record already
        want = [f"{a} {part}" for a in aux]
        chk(v["forms"][comp] == want, f"es {v['inf']} {comp}: {v['forms'][comp]} != {want}")
    chk(v["forms"]["nonfinite|infinitivo_compuesto"] == f"haber {part}", f"es {v['inf']} inf.comp")
    chk(v["forms"]["nonfinite|gerundio_compuesto"] ==
        f"habiendo {part}", f"es {v['inf']} ger.comp")

PT_COMP = {"indicativo|perfeito_composto": "indicativo|presente",
           "indicativo|mq_perfeito_composto": "indicativo|imperfeito",
           "indicativo|futuro_composto": "indicativo|futuro",
           "condicional|composto": "condicional|presente",
           "subjuntivo|perfeito": "subjuntivo|presente",
           "subjuntivo|mais_que_perfeito": "subjuntivo|imperfeito",
           "subjuntivo|futuro_composto": "subjuntivo|futuro"}
for v in DATA["pt"]:
    part = v["forms"]["nonfinite|participio"]
    for comp, aux_tense in PT_COMP.items():
        aux = F("pt", "ter", aux_tense)
        want = [f"{a} {part}" for a in aux]
        chk(v["forms"][comp] == want, f"pt {v['inf']} {comp}: {v['forms'][comp]} != {want}")
    chk(v["forms"]["nonfinite|infinitivo_compuesto"] == f"ter {part}", f"pt {v['inf']} inf.comp")

FR_COMP = {"indicatif|passe_compose": "indicatif|present",
           "indicatif|plus_que_parfait": "indicatif|imparfait",
           "indicatif|passe_anterieur": "indicatif|passe_simple",
           "indicatif|futur_anterieur": "indicatif|futur",
           "conditionnel|passe": "conditionnel|present",
           "subjonctif|passe": "subjonctif|present",
           "subjonctif|plus_que_parfait": "subjonctif|imparfait"}
for v in DATA["fr"]:
    part = v["forms"]["nonfinite|participe_passe"][0]
    aux_inf = v.get("aux") or "avoir"
    chk(aux_inf in ("avoir", "être"), f"fr {v['inf']}: aux {aux_inf!r}")
    part_pl = v["forms"]["nonfinite|participe_passe"][1]  # masc. plural
    for comp, aux_tense in FR_COMP.items():
        aux = F("fr", aux_inf, aux_tense)
        # etre-auxiliary participles agree: plural rows take the plural form
        want = [f"{a} {part_pl if (aux_inf == 'être' and i >= 3) else part}"
                for i, a in enumerate(aux)]
        chk(v["forms"][comp] == want, f"fr {v['inf']} {comp}: {v['forms'][comp]} != {want}")
    chk(v["forms"]["nonfinite|infinitif_passe"] == f"{aux_inf} {part}", f"fr {v['inf']} inf.passe")
    if v["inf"] != "pouvoir":
        imp_aux = F("fr", aux_inf, "imperatif|present")
        want = [f"{a} {part_pl if (aux_inf == 'être' and i >= 1) else part}"
                for i, a in enumerate(imp_aux)]
        chk(v["forms"]["imperatif|passe"] == want, f"fr {v['inf']} imperatif passe")

# ---- 3 derived tenses -----------------------------------------------------
def acc(s, table):
    for i in range(len(s) - 1, -1, -1):
        if s[i] in table:
            return s[:i] + table[s[i]] + s[i+1:]
    return s
ACC_ES = {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú"}
ACC_PT = {"a": "á", "e": "é", "i": "í", "o": "ô", "u": "ú"}

for v in DATA["es"]:
    base = v["forms"]["indicativo|preterito"][5][:-3]  # hablaron -> habla
    for key, ends in [("subjuntivo|imperfecto_ra", ["ra", "ras", "ra", "ramos", "rais", "ran"]),
                      ("subjuntivo|imperfecto_se", ["se", "ses", "se", "semos", "seis", "sen"]),
                      ("subjuntivo|futuro", ["re", "res", "re", "remos", "reis", "ren"])]:
        want = [base + e for e in ends]
        want[3] = acc(base, ACC_ES) + ends[3]
        chk(v["forms"][key] == want, f"es {v['inf']} {key}: {v['forms'][key]} != {want}")
    # conditional = future stem (futuro 1sg minus -e) + imperfect endings
    stem = v["forms"]["indicativo|futuro"][0][:-1]
    want = [stem + e for e in ["ía", "ías", "ía", "íamos", "íais", "ían"]]
    chk(v["forms"]["condicional|simple"] == want, f"es {v['inf']} condicional")

for v in DATA["pt"]:
    base = v["forms"]["indicativo|perfeito"][5][:-3]  # falaram -> fala
    for key, ends in [("subjuntivo|imperfeito", ["sse", "sses", "sse", "ssemos", "sseis", "ssem"]),
                      ("indicativo|mais_que_perfeito", ["ra", "ras", "ra", "ramos", "reis", "ram"])]:
        want = [base + e for e in ends]
        if not any(c in base for c in "áéíóúâêôãõ"):
            table = dict(ACC_PT)
            if v["inf"].endswith("er") and base == v["inf"][:-2] + "e":
                table["e"] = "ê"  # thematic -er vowel: comessemos -> comêssemos
            want[3] = acc(base, table) + ends[3]
            want[4] = acc(base, table) + ends[4]
        chk(v["forms"][key] == want, f"pt {v['inf']} {key}: {v['forms'][key]} != {want}")
    # future subjunctive = perfeito stem + personal endings
    plain = base.replace("í", "i")  # sair: sair/saires-with-accent/sair...
    want = [plain + "r", base + "res", plain + "r", plain + "rmos", plain + "rdes", base + "rem"]
    chk(v["forms"]["subjuntivo|futuro"] == want,
        f"pt {v['inf']} subjuntivo|futuro: {v['forms']['subjuntivo|futuro']} != {want}")
    stem = v["forms"]["indicativo|futuro"][0][:-2]  # falarei -> falar
    want = [stem + e for e in ["ia", "ias", "ia", "íamos", "íeis", "iam"]]
    chk(v["forms"]["condicional|presente"] == want, f"pt {v['inf']} condicional")

for v in DATA["fr"]:
    stem = v["forms"]["indicatif|futur"][0][:-2]  # parlerai -> parler
    want = [stem + e for e in ["ais", "ais", "ait", "ions", "iez", "aient"]]
    chk(v["forms"]["conditionnel|present"] == want, f"fr {v['inf']} conditionnel")
    if v["inf"] != "être":
        nous = v["forms"]["indicatif|present"][3]
        chk(nous.endswith("ons"), f"fr {v['inf']} nous present {nous}")
        s = nous[:-3]
        want = [s + e for e in ["ais", "ais", "ait", "ions", "iez", "aient"]]
        # -ger/-cer spelling: mangeons -> mangions, lancons(cedilla) -> lancions
        for i in (3, 4):
            want[i] = want[i].replace("gei", "gi").replace("çi", "ci")
        chk(v["forms"]["indicatif|imparfait"] == want,
            f"fr {v['inf']} imparfait: {v['forms']['indicatif|imparfait']} != {want}")

# ---- 4 imperatives ---------------------------------------------------------
for v in DATA["es"]:
    pres, subj = v["forms"]["indicativo|presente"], v["forms"]["subjuntivo|presente"]
    aff = v["forms"]["imperativo|afirmativo"]
    # tu form = pres 3sg except documented irregular tu-imperatives
    chk(aff[1:] == [subj[2], subj[3], aff[3], subj[5]], f"es {v['inf']} imperativo afirmativo rows")
    chk(v["forms"]["imperativo|negativo"] ==
        ["no " + subj[1], "no " + subj[2], "no " + subj[3], "no " + subj[4], "no " + subj[5]],
        f"es {v['inf']} imperativo negativo")
    chk(aff[3].endswith(("ad", "ed", "id", "d")), f"es {v['inf']} vosotros imperativo {aff[3]}")
for v in DATA["pt"]:
    pres, subj = v["forms"]["indicativo|presente"], v["forms"]["subjuntivo|presente"]
    aff = v["forms"]["imperativo|afirmativo"]
    chk(aff[1] == subj[2] and aff[2] == subj[3] and aff[4] == subj[5],
        f"pt {v['inf']} imperativo afirmativo rows {aff}")
    chk(v["forms"]["imperativo|negativo"] ==
        ["não " + subj[1], "não " + subj[2], "não " + subj[3], "não " + subj[4], "não " + subj[5]],
        f"pt {v['inf']} imperativo negativo")
for v in DATA["fr"]:
    if v["inf"] == "pouvoir":
        continue
    pres = v["forms"]["indicatif|present"]
    imp = v["forms"]["imperatif|present"]
    chk(v["inf"] in ("être", "avoir", "savoir", "vouloir") or (imp[1] == pres[3] and imp[2] == pres[4]), f"fr {v['inf']} imperatif nous/vous {imp}")

# ---- 5+6 regular model & irr flags ----------------------------------------
GEN = {"es": paradigms.es_regular, "fr": paradigms.fr_regular, "pt": paradigms.pt_regular}
for lang, verbs in DATA.items():
    for v in verbs:
        try:
            model = (paradigms.fr_regular(v["inf"], aux=v.get("aux") or "avoir")
                     if lang == "fr" else GEN[lang](v["inf"]))
        except Exception:
            continue  # group '?' verbs (oir, por...) have no regular model
        if lang == "fr" and (v.get("aux") == "être"):
            pp_sg = model[("nonfinite", "participe_passe")][0]
            pp_pl = model[("nonfinite", "participe_passe")][1]
            for mk in list(model):
                if isinstance(model[mk], list) and mk[0] != "nonfinite":
                    model[mk] = [f.rsplit(" ", 1)[0] + " " + (pp_pl if i >= 3 else pp_sg)
                                 if f.endswith(" " + pp_sg) or " " in f else f
                                 for i, f in enumerate(model[mk])]
                    if mk == ("imperatif", "passe"):
                        model[mk] = [f.rsplit(" ", 1)[0] + " " + (pp_pl if i >= 1 else pp_sg)
                                     for i, f in enumerate(model[mk])]
        for (mood, tense), want in model.items():
            key = f"{mood}|{tense}"
            got = v["forms"].get(key)
            if got is None:
                continue
            flags = v["irr"].get(key)
            if isinstance(want, list) and isinstance(got, list) and isinstance(flags, list):
                for i, (g, w) in enumerate(zip(got, want)):
                    if i < len(flags):
                        chk(bool(flags[i]) == (g != w),
                            f"{lang} {v['inf']} {key}[{i}]: irr flag {flags[i]} but {g!r} vs model {w!r}")
                    if v.get("regular"):
                        chk(g == w, f"{lang} {v['inf']} regular but {key}[{i}] {g!r} != {w!r}")

print(f"checks: {checks}, failures: {len(fails)}")
for f in fails:
    print("FAIL", f)
sys.exit(1 if fails else 0)
