#!/usr/bin/env python3
"""Cross-verification of the shipped dataset against a second, independent
conjugator (mlconjug3, MIT). Compares every simple tense + gerund +
participle for all 1,500 verbs and writes tests/crosscheck_report.txt.

Where the two engines agree, confidence is high. Disagreements are listed
for human review — neither engine is treated as gospel (mlconjug3's ES data
merges an ML-predicted duplicate paradigm into some verbs; only its
lowercase-key paradigm is read here).

Requires the scratch venv (verbecc/mlconjug3 env): run with that python.
"""
import json, os, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ES_KEYS = {
    "indicativo|presente": ("Indicativo", "Indicativo presente"),
    "indicativo|imperfecto": ("Indicativo", "Indicativo pretérito imperfecto"),
    "indicativo|preterito": ("Indicativo", "Indicativo pretérito perfecto simple"),
    "indicativo|futuro": ("Indicativo", "Indicativo futuro"),
    "condicional|simple": ("Condicional", "Condicional Condicional"),
    "subjuntivo|presente": ("Subjuntivo", "Subjuntivo presente"),
    "subjuntivo|imperfecto_ra": ("Subjuntivo", "Subjuntivo pretérito imperfecto 1"),
    "subjuntivo|imperfecto_se": ("Subjuntivo", "Subjuntivo pretérito imperfecto 2"),
    "imperativo|afirmativo": ("Imperativo", "Imperativo Afirmativo"),
}
FR_KEYS = {
    "indicatif|present": ("Indicatif", "Présent"),
    "indicatif|imparfait": ("Indicatif", "Imparfait"),
    "indicatif|passe_simple": ("Indicatif", "Passé Simple"),
    "indicatif|futur": ("Indicatif", "Futur"),
    "conditionnel|present": ("Conditionnel", "Présent"),
    "subjonctif|present": ("Subjonctif", "Présent"),
    "subjonctif|imparfait": ("Subjonctif", "Imparfait"),
}
PT_KEYS = {
    "indicativo|presente": ("Indicativo", "Indicativo presente"),
    "indicativo|imperfeito": ("Indicativo", "Indicativo pretérito imperfeito"),
    "indicativo|perfeito": ("Indicativo", "Indicativo pretérito perfeito simples"),
    "indicativo|mais_que_perfeito": ("Indicativo", "Indicativo Pretérito Mais que Perfeito Simples"),
    "indicativo|futuro": ("Indicativo", "Indicativo Futuro do Presente Simples"),
    "condicional|presente": ("Condicional", "Condicional Futuro do Pretérito Simples"),
    "subjuntivo|presente": ("Conjuntivo", "Conjuntivo  Subjuntivo Presente"),
    "subjuntivo|imperfeito": ("Conjuntivo", "Conjuntivo  Subjuntivo Pretérito Imperfeito"),
    "subjuntivo|futuro": ("Conjuntivo", "Conjuntivo  Subjuntivo Futuro Simples"),
    "nonfinite|infinitivo_pessoal": ("Infinitivo", "Infinitivo Pessoal Presente"),
}
KEYS = {"es": ES_KEYS, "fr": FR_KEYS, "pt": PT_KEYS}
PERSONS = {
    "es": ["yo", "tú", "él", "nosotros", "vosotros", "ellos"],
    "fr": ["je", "tu", "il", "nous", "vous", "ils"],
    "pt": ["eu", "tu", "ele", "nós", "vós", "eles"],
}


def ml_forms(ml, lang, mood, tense):
    """Return the 6 forms from mlconjug3 full_forms for a mood/tense, or None."""
    tenses = ml.full_forms.get(mood)
    if not tenses or tense not in tenses:
        return None
    d = tenses[tense]
    if not isinstance(d, dict) or not d:
        return None
    out = []
    for want in PERSONS[lang]:
        got = None
        for k, v in d.items():
            if k == want or (isinstance(k, str) and k.startswith(want + " ")):
                got = v
                break
        out.append(got)
    return out


def main():
    from mlconjug3 import Conjugator
    lines = []
    grand_cells = grand_diff = 0
    for lang in ("es", "fr", "pt"):
        data = json.load(open(os.path.join(ROOT, "data", f"verbs_{lang}.json"), encoding="utf-8"))
        cg = Conjugator(language=lang)
        cells = diffs = 0
        diff_verbs = Counter()
        examples = []
        predicted = missing = 0
        for rec in data["verbs"]:
            inf = rec["inf"]
            try:
                ml = cg.conjugate(inf)
            except Exception:  # noqa: BLE001
                missing += 1
                continue
            if getattr(ml, "predicted", False):
                predicted += 1
                continue
            for key, (mood, tense) in KEYS[lang].items():
                mine = rec["forms"].get(key)
                if lang == "es" and key == "imperativo|afirmativo":
                    d = ml.full_forms.get(mood, {}).get(tense, {})
                    theirs = ([d.get(p) for p in ("tú", "él", "nosotros", "vosotros", "ellos")]
                              if isinstance(d, dict) else None)
                else:
                    theirs = ml_forms(ml, lang, mood, tense)
                if mine is None or theirs is None:
                    continue
                for i, (a, b) in enumerate(zip(mine, theirs)):
                    if b is None:
                        continue
                    cells += 1
                    if a != b:
                        diffs += 1
                        diff_verbs[inf] += 1
                        if len(examples) < 400:
                            examples.append(f"{inf} {key}[{i}]: ours={a!r} mlconjug={b!r}")
            # gerund + participle
            if lang == "es":
                g = ml.full_forms.get("Gerundio", {}).get("Gerundio Gerondio", {})
                gv = list(g.values())[0] if isinstance(g, dict) and g else None
                pv = ml.full_forms.get("Participo", {}).get("Participo Participo")
                for key, b in (("nonfinite|gerundio", gv), ("nonfinite|participio", pv)):
                    a = rec["forms"].get(key)
                    if a and b:
                        cells += 1
                        if a != b:
                            diffs += 1
                            diff_verbs[inf] += 1
                            examples.append(f"{inf} {key}: ours={a!r} mlconjug={b!r}")
            elif lang == "pt":
                g = ml.full_forms.get("Gerúndio", {}).get("Gerúndio Gerúndio", {})
                gv = g.get(0) if isinstance(g, dict) else None
                pv = ml.full_forms.get("Particípio", {}).get("Particípio Particípio")
                for key, b in (("nonfinite|gerundio", gv), ("nonfinite|participio", pv)):
                    a = rec["forms"].get(key)
                    if a and b:
                        cells += 1
                        if a != b:
                            diffs += 1
                            diff_verbs[inf] += 1
                            examples.append(f"{inf} {key}: ours={a!r} mlconjug={b!r}")
            elif lang == "fr":
                pp = ml.full_forms.get("Participe", {}).get("Participe Passé", {})
                bv = None
                if isinstance(pp, dict):
                    for k, v in pp.items():
                        if k.startswith("masculin singulier"):
                            bv = v
                ppr = ml.full_forms.get("Participe", {}).get("Participe Présent")
                for key, b in (("nonfinite|participe_passe", bv), ("nonfinite|participe_present", ppr)):
                    a = rec["forms"].get(key)
                    if key == "nonfinite|participe_passe" and isinstance(a, list):
                        a = a[0]
                    if a and b:
                        cells += 1
                        if a != b:
                            diffs += 1
                            diff_verbs[inf] += 1
                            examples.append(f"{inf} {key}: ours={a!r} mlconjug={b!r}")
        grand_cells += cells
        grand_diff += diffs
        lines.append(f"== {lang}: {cells} cells compared, {diffs} differ "
                     f"({100.0 * (cells - diffs) / max(cells,1):.2f}% agreement); "
                     f"mlconjug predicted (excluded): {predicted}; failed: {missing}")
        lines.append(f"   verbs with >=1 differing cell: {len(diff_verbs)}")
        for ex in examples:
            lines.append("   " + ex)
        print(lines[-2], flush=True)
    lines.insert(0, f"TOTAL: {grand_cells} cells, {grand_diff} differ, "
                    f"{100.0 * (grand_cells - grand_diff) / max(grand_cells,1):.2f}% agreement")
    with open(os.path.join(ROOT, "tests", "crosscheck_report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(lines[0])


if __name__ == "__main__":
    sys.exit(main())
