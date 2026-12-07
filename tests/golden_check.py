#!/usr/bin/env python3
"""Golden checks: hand-encoded standard-reference forms for the most famous
irregular verbs, asserted form-by-form against the shipped dataset.

The expected forms below are the standard tables as published by the RAE /
SpanishDict (ES), Le Conjugueur / Larousse (FR) and conjugacao.com.br /
Priberam (PT). Run: python3 tests/golden_check.py  →  exit 0 = all pass.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# key: "mood|tense" -> expected 6 forms (or string / list for nonfinite)
GOLD = {
    "es": {
        "ser": {
            "indicativo|presente": ["soy", "eres", "es", "somos", "sois", "son"],
            "indicativo|imperfecto": ["era", "eras", "era", "éramos", "erais", "eran"],
            "indicativo|preterito": ["fui", "fuiste", "fue", "fuimos", "fuisteis", "fueron"],
            "indicativo|futuro": ["seré", "serás", "será", "seremos", "seréis", "serán"],
            "subjuntivo|presente": ["sea", "seas", "sea", "seamos", "seáis", "sean"],
            "subjuntivo|imperfecto_ra": ["fuera", "fueras", "fuera", "fuéramos", "fuerais", "fueran"],
            "imperativo|afirmativo": ["sé", "sea", "seamos", "sed", "sean"],
            "nonfinite|gerundio": "siendo",
            "nonfinite|participio": "sido",
        },
        "ir": {
            "indicativo|presente": ["voy", "vas", "va", "vamos", "vais", "van"],
            "indicativo|imperfecto": ["iba", "ibas", "iba", "íbamos", "ibais", "iban"],
            "indicativo|preterito": ["fui", "fuiste", "fue", "fuimos", "fuisteis", "fueron"],
            "subjuntivo|presente": ["vaya", "vayas", "vaya", "vayamos", "vayáis", "vayan"],
            "imperativo|afirmativo": ["ve", "vaya", "vayamos", "id", "vayan"],
            "nonfinite|gerundio": "yendo",
            "nonfinite|participio": "ido",
        },
        "tener": {
            "indicativo|presente": ["tengo", "tienes", "tiene", "tenemos", "tenéis", "tienen"],
            "indicativo|preterito": ["tuve", "tuviste", "tuvo", "tuvimos", "tuvisteis", "tuvieron"],
            "indicativo|futuro": ["tendré", "tendrás", "tendrá", "tendremos", "tendréis", "tendrán"],
            "condicional|simple": ["tendría", "tendrías", "tendría", "tendríamos", "tendríais", "tendrían"],
            "subjuntivo|presente": ["tenga", "tengas", "tenga", "tengamos", "tengáis", "tengan"],
            "subjuntivo|imperfecto_ra": ["tuviera", "tuvieras", "tuviera", "tuviéramos", "tuvierais", "tuvieran"],
            "imperativo|afirmativo": ["ten", "tenga", "tengamos", "tened", "tengan"],
            "nonfinite|gerundio": "teniendo",
            "nonfinite|participio": "tenido",
        },
        "estar": {
            "indicativo|presente": ["estoy", "estás", "está", "estamos", "estáis", "están"],
            "indicativo|preterito": ["estuve", "estuviste", "estuvo", "estuvimos", "estuvisteis", "estuvieron"],
            "subjuntivo|presente": ["esté", "estés", "esté", "estemos", "estéis", "estén"],
            "imperativo|afirmativo": ["está", "esté", "estemos", "estad", "estén"],
            "nonfinite|gerundio": "estando",
            "nonfinite|participio": "estado",
        },
        "haber": {
            "indicativo|presente": ["he", "has", "ha", "hemos", "habéis", "han"],
            "indicativo|preterito": ["hube", "hubiste", "hubo", "hubimos", "hubisteis", "hubieron"],
            "subjuntivo|presente": ["haya", "hayas", "haya", "hayamos", "hayáis", "hayan"],
            "subjuntivo|imperfecto_ra": ["hubiera", "hubieras", "hubiera", "hubiéramos", "hubierais", "hubieran"],
            "nonfinite|gerundio": "habiendo",
            "nonfinite|participio": "habido",
        },
        "hablar": {
            "indicativo|presente": ["hablo", "hablas", "habla", "hablamos", "habláis", "hablan"],
            "indicativo|preterito": ["hablé", "hablaste", "habló", "hablamos", "hablasteis", "hablaron"],
        },
    },
    "fr": {
        "être": {
            "indicatif|present": ["suis", "es", "est", "sommes", "êtes", "sont"],
            "indicatif|imparfait": ["étais", "étais", "était", "étions", "étiez", "étaient"],
            "indicatif|passe_simple": ["fus", "fus", "fut", "fûmes", "fûtes", "furent"],
            "indicatif|futur": ["serai", "seras", "sera", "serons", "serez", "seront"],
            "subjonctif|present": ["sois", "sois", "soit", "soyons", "soyez", "soient"],
            "subjonctif|imparfait": ["fusse", "fusses", "fût", "fussions", "fussiez", "fussent"],
            "imperatif|present": ["sois", "soyons", "soyez"],
            "nonfinite|participe_present": "étant",
            "nonfinite|participe_passe": ["été", "été", "été", "été"],
        },
        "avoir": {
            "indicatif|present": ["ai", "as", "a", "avons", "avez", "ont"],
            "indicatif|passe_simple": ["eus", "eus", "eut", "eûmes", "eûtes", "eurent"],
            "indicatif|futur": ["aurai", "auras", "aura", "aurons", "aurez", "auront"],
            "subjonctif|present": ["aie", "aies", "ait", "ayons", "ayez", "aient"],
            "imperatif|present": ["aie", "ayons", "ayez"],
            "nonfinite|participe_present": "ayant",
            "nonfinite|participe_passe": ["eu", "eus", "eue", "eues"],
        },
        "aller": {
            "indicatif|present": ["vais", "vas", "va", "allons", "allez", "vont"],
            "indicatif|futur": ["irai", "iras", "ira", "irons", "irez", "iront"],
            "indicatif|passe_compose": ["suis allé", "es allé", "est allé", "sommes allés", "êtes allés", "sont allés"],
            "subjonctif|present": ["aille", "ailles", "aille", "allions", "alliez", "aillent"],
            "imperatif|present": ["va", "allons", "allez"],
            "nonfinite|participe_passe": ["allé", "allés", "allée", "allées"],
        },
        "faire": {
            "indicatif|present": ["fais", "fais", "fait", "faisons", "faites", "font"],
            "indicatif|passe_simple": ["fis", "fis", "fit", "fîmes", "fîtes", "firent"],
            "indicatif|futur": ["ferai", "feras", "fera", "ferons", "ferez", "feront"],
            "subjonctif|present": ["fasse", "fasses", "fasse", "fassions", "fassiez", "fassent"],
            "imperatif|present": ["fais", "faisons", "faites"],
            "nonfinite|participe_present": "faisant",
            "nonfinite|participe_passe": ["fait", "faits", "faite", "faites"],
        },
        "parler": {
            "indicatif|present": ["parle", "parles", "parle", "parlons", "parlez", "parlent"],
            "indicatif|passe_compose": ["ai parlé", "as parlé", "a parlé", "avons parlé", "avez parlé", "ont parlé"],
        },
    },
    "pt": {
        "ser": {
            "indicativo|presente": ["sou", "és", "é", "somos", "sois", "são"],
            "indicativo|imperfeito": ["era", "eras", "era", "éramos", "éreis", "eram"],
            "indicativo|perfeito": ["fui", "foste", "foi", "fomos", "fostes", "foram"],
            "indicativo|mais_que_perfeito": ["fora", "foras", "fora", "fôramos", "fôreis", "foram"],
            "indicativo|futuro": ["serei", "serás", "será", "seremos", "sereis", "serão"],
            "subjuntivo|presente": ["seja", "sejas", "seja", "sejamos", "sejais", "sejam"],
            "subjuntivo|imperfeito": ["fosse", "fosses", "fosse", "fôssemos", "fôsseis", "fossem"],
            "subjuntivo|futuro": ["for", "fores", "for", "formos", "fordes", "forem"],
            "imperativo|afirmativo": ["sê", "seja", "sejamos", "sede", "sejam"],
            "nonfinite|gerundio": "sendo",
            "nonfinite|participio": "sido",
            "nonfinite|infinitivo_pessoal": ["ser", "seres", "ser", "sermos", "serdes", "serem"],
        },
        "ir": {
            "indicativo|presente": ["vou", "vais", "vai", "vamos", "ides", "vão"],
            "indicativo|perfeito": ["fui", "foste", "foi", "fomos", "fostes", "foram"],
            "subjuntivo|presente": ["vá", "vás", "vá", "vamos", "vades", "vão"],
            "subjuntivo|futuro": ["for", "fores", "for", "formos", "fordes", "forem"],
            "imperativo|afirmativo": ["vai", "vá", "vamos", "ide", "vão"],
            "nonfinite|gerundio": "indo",
            "nonfinite|participio": "ido",
        },
        "ter": {
            "indicativo|presente": ["tenho", "tens", "tem", "temos", "tendes", "têm"],
            "indicativo|perfeito": ["tive", "tiveste", "teve", "tivemos", "tivestes", "tiveram"],
            "subjuntivo|presente": ["tenha", "tenhas", "tenha", "tenhamos", "tenhais", "tenham"],
            "subjuntivo|imperfeito": ["tivesse", "tivesses", "tivesse", "tivéssemos", "tivésseis", "tivessem"],
            "subjuntivo|futuro": ["tiver", "tiveres", "tiver", "tivermos", "tiverdes", "tiverem"],
            "imperativo|afirmativo": ["tem", "tenha", "tenhamos", "tende", "tenham"],
            "nonfinite|gerundio": "tendo",
            "nonfinite|participio": "tido",
        },
        "estar": {
            "indicativo|presente": ["estou", "estás", "está", "estamos", "estais", "estão"],
            "indicativo|perfeito": ["estive", "estiveste", "esteve", "estivemos", "estivestes", "estiveram"],
            "subjuntivo|presente": ["esteja", "estejas", "esteja", "estejamos", "estejais", "estejam"],
            "subjuntivo|imperfeito": ["estivesse", "estivesses", "estivesse", "estivéssemos", "estivésseis", "estivessem"],
            "subjuntivo|futuro": ["estiver", "estiveres", "estiver", "estivermos", "estiverdes", "estiverem"],
            "imperativo|afirmativo": ["está", "esteja", "estejamos", "estai", "estejam"],
            "nonfinite|gerundio": "estando",
            "nonfinite|participio": "estado",
        },
        "fazer": {
            "indicativo|presente": ["faço", "fazes", "faz", "fazemos", "fazeis", "fazem"],
            "indicativo|perfeito": ["fiz", "fizeste", "fez", "fizemos", "fizestes", "fizeram"],
            "indicativo|mais_que_perfeito": ["fizera", "fizeras", "fizera", "fizéramos", "fizéreis", "fizeram"],
            "indicativo|futuro": ["farei", "farás", "fará", "faremos", "fareis", "farão"],
            "condicional|presente": ["faria", "farias", "faria", "faríamos", "faríeis", "fariam"],
            "subjuntivo|presente": ["faça", "faças", "faça", "façamos", "façais", "façam"],
            "subjuntivo|imperfeito": ["fizesse", "fizesses", "fizesse", "fizéssemos", "fizésseis", "fizessem"],
            "subjuntivo|futuro": ["fizer", "fizeres", "fizer", "fizermos", "fizerdes", "fizerem"],
            "imperativo|afirmativo": ["faze", "faça", "façamos", "fazei", "façam"],
            "nonfinite|gerundio": "fazendo",
            "nonfinite|participio": "feito",
        },
        "falar": {
            "indicativo|presente": ["falo", "falas", "fala", "falamos", "falais", "falam"],
            "indicativo|perfeito": ["falei", "falaste", "falou", "falamos", "falastes", "falaram"],
        },
    },
}


def main():
    total = passed = 0
    fails = []
    for lang, verbs in GOLD.items():
        data = json.load(open(os.path.join(ROOT, "data", f"verbs_{lang}.json"), encoding="utf-8"))
        by_inf = {v["inf"]: v for v in data["verbs"]}
        for inf, tenses in verbs.items():
            if inf not in by_inf:
                fails.append(f"{lang} {inf}: MISSING from dataset")
                total += len(tenses)
                continue
            forms = by_inf[inf]["forms"]
            for key, expected in tenses.items():
                total += 1
                got = forms.get(key)
                if got == expected:
                    passed += 1
                else:
                    fails.append(f"{lang} {inf} {key}:\n  expected {expected}\n  got      {got}")
    print(f"golden checks: {passed}/{total} passed")
    for f in fails:
        print("FAIL", f)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
