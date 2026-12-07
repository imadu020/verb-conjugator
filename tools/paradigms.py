#!/usr/bin/env python3
"""Regular-paradigm generators for ES / FR / PT.

Used for two things:
  1. Irregular highlighting — a shipped form is flagged "irregular" when it
     differs from the regular paradigm for the verb's ending group.
  2. As the reference implementation the client-side "regular pattern"
     conjugator (assets/js/regular.js) mirrors — tests assert they agree.

Canonical tense keys (shared with tools/extract_data.py and build.py):

ES  indicativo:  presente imperfecto preterito futuro perfecto pluscuamperfecto
                 futuro_perfecto anterior
    condicional: simple perfecto
    subjuntivo:  presente imperfecto_ra imperfecto_se futuro perfecto
                 pluscuamperfecto_ra pluscuamperfecto_se futuro_perfecto
    imperativo:  afirmativo negativo      (rows: tú, usted, nosotros, vosotros, ustedes)
    nonfinite:   infinitivo infinitivo_compuesto gerundio gerundio_compuesto participio

FR  indicatif:   present imparfait passe_simple futur passe_compose
                 plus_que_parfait passe_anterieur futur_anterieur
    conditionnel: present passe
    subjonctif:  present imparfait passe plus_que_parfait
    imperatif:   present passe            (rows: tu, nous, vous)
    nonfinite:   infinitif infinitif_passe participe_present participe_passe gerondif

PT  indicativo:  presente imperfeito perfeito mais_que_perfeito futuro
                 perfeito_composto mq_perfeito_composto futuro_composto
    condicional: presente composto
    subjuntivo:  presente imperfeito futuro perfeito mais_que_perfeito futuro_composto
    imperativo:  afirmativo negativo      (rows: tu, você, nós, vós, vocês)
    nonfinite:   infinitivo infinitivo_composto gerundio participio infinitivo_pessoal
"""

# ---------------------------------------------------------------- utilities
_ACC = {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú"}
_ACC_PT = {"a": "á", "e": "ê", "i": "í", "o": "ô", "u": "ú"}


def accent_last_vowel(s, table=_ACC):
    for i in range(len(s) - 1, -1, -1):
        if s[i] in table:
            return s[:i] + table[s[i]] + s[i + 1:]
    return s


def _join(forms):
    return [f for f in forms]


# ---------------------------------------------------------------- SPANISH
HABER = {
    ("indicativo", "presente"): ["he", "has", "ha", "hemos", "habéis", "han"],
    ("indicativo", "imperfecto"): ["había", "habías", "había", "habíamos", "habíais", "habían"],
    ("indicativo", "preterito"): ["hube", "hubiste", "hubo", "hubimos", "hubisteis", "hubieron"],
    ("indicativo", "futuro"): ["habré", "habrás", "habrá", "habremos", "habréis", "habrán"],
    ("condicional", "simple"): ["habría", "habrías", "habría", "habríamos", "habríais", "habrían"],
    ("subjuntivo", "presente"): ["haya", "hayas", "haya", "hayamos", "hayáis", "hayan"],
    ("subjuntivo", "imperfecto_ra"): ["hubiera", "hubieras", "hubiera", "hubiéramos", "hubierais", "hubieran"],
    ("subjuntivo", "imperfecto_se"): ["hubiese", "hubieses", "hubiese", "hubiésemos", "hubieseis", "hubiesen"],
    ("subjuntivo", "futuro"): ["hubiere", "hubieres", "hubiere", "hubiéremos", "hubiereis", "hubieren"],
}


def es_regular(inf):
    """Full regular paradigm for a Spanish -ar/-er/-ir verb."""
    end = inf[-2:]
    stem = inf[:-2]
    out = {}
    pres = {
        "ar": ["o", "as", "a", "amos", "áis", "an"],
        "er": ["o", "es", "e", "emos", "éis", "en"],
        "ir": ["o", "es", "e", "imos", "ís", "en"],
    }[end]
    out[("indicativo", "presente")] = [stem + e for e in pres]
    impf_end = (["aba", "abas", "aba", "ábamos", "abais", "aban"] if end == "ar"
                else ["ía", "ías", "ía", "íamos", "íais", "ían"])
    out[("indicativo", "imperfecto")] = [stem + e for e in impf_end]
    pret_end = (["é", "aste", "ó", "amos", "asteis", "aron"] if end == "ar"
                else ["í", "iste", "ió", "imos", "isteis", "ieron"])
    pret = [stem + e for e in pret_end]
    out[("indicativo", "preterito")] = pret
    out[("indicativo", "futuro")] = [inf + e for e in ["é", "ás", "á", "emos", "éis", "án"]]
    out[("condicional", "simple")] = [inf + e for e in ["ía", "ías", "ía", "íamos", "íais", "ían"]]
    subj_end = (["e", "es", "e", "emos", "éis", "en"] if end == "ar"
                else ["a", "as", "a", "amos", "áis", "an"])
    subj = [stem + e for e in subj_end]
    out[("subjuntivo", "presente")] = subj
    base = pret[5][:-3]  # hablaron -> habla ; comieron -> comie
    ra = [base + e for e in ["ra", "ras", "ra", "ramos", "rais", "ran"]]
    ra[3] = accent_last_vowel(base) + "ramos"
    out[("subjuntivo", "imperfecto_ra")] = ra
    se = [base + e for e in ["se", "ses", "se", "semos", "seis", "sen"]]
    se[3] = accent_last_vowel(base) + "semos"
    out[("subjuntivo", "imperfecto_se")] = se
    fut = [base + e for e in ["re", "res", "re", "remos", "reis", "ren"]]
    fut[3] = accent_last_vowel(base) + "remos"
    out[("subjuntivo", "futuro")] = fut
    ger = stem + ("ando" if end == "ar" else "iendo")
    part = stem + ("ado" if end == "ar" else "ido")
    out[("nonfinite", "infinitivo")] = inf
    out[("nonfinite", "infinitivo_compuesto")] = "haber " + part
    out[("nonfinite", "gerundio")] = ger
    out[("nonfinite", "gerundio_compuesto")] = "habiendo " + part
    out[("nonfinite", "participio")] = part
    # compounds
    out[("indicativo", "perfecto")] = [h + " " + part for h in HABER[("indicativo", "presente")]]
    out[("indicativo", "pluscuamperfecto")] = [h + " " + part for h in HABER[("indicativo", "imperfecto")]]
    out[("indicativo", "futuro_perfecto")] = [h + " " + part for h in HABER[("indicativo", "futuro")]]
    out[("indicativo", "anterior")] = [h + " " + part for h in HABER[("indicativo", "preterito")]]
    out[("condicional", "perfecto")] = [h + " " + part for h in HABER[("condicional", "simple")]]
    out[("subjuntivo", "perfecto")] = [h + " " + part for h in HABER[("subjuntivo", "presente")]]
    pqp_ra = [h + " " + part for h in HABER[("subjuntivo", "imperfecto_ra")]]
    out[("subjuntivo", "pluscuamperfecto_ra")] = pqp_ra
    out[("subjuntivo", "pluscuamperfecto_se")] = [h + " " + part for h in HABER[("subjuntivo", "imperfecto_se")]]
    out[("subjuntivo", "futuro_perfecto")] = [h + " " + part for h in HABER[("subjuntivo", "futuro")]]
    # imperativo: rows tú, usted, nosotros, vosotros, ustedes
    vos = stem + {"ar": "ad", "er": "ed", "ir": "id"}[end]
    out[("imperativo", "afirmativo")] = [out[("indicativo", "presente")][2], subj[2], subj[3], vos, subj[5]]
    out[("imperativo", "negativo")] = ["no " + subj[1], "no " + subj[2], "no " + subj[3],
                                       "no " + subj[4], "no " + subj[5]]
    return out


# ---------------------------------------------------------------- PORTUGUESE
TER = {
    ("indicativo", "presente"): ["tenho", "tens", "tem", "temos", "tendes", "têm"],
    ("indicativo", "imperfeito"): ["tinha", "tinhas", "tinha", "tínhamos", "tínheis", "tinham"],
    ("indicativo", "perfeito"): ["tive", "tiveste", "teve", "tivemos", "tivestes", "tiveram"],
    ("indicativo", "mais_que_perfeito"): ["tivera", "tiveras", "tivera", "tivéramos", "tivéreis", "tiveram"],
    ("indicativo", "futuro"): ["terei", "terás", "terá", "teremos", "tereis", "terão"],
    ("condicional", "presente"): ["teria", "terias", "teria", "teríamos", "teríeis", "teriam"],
    ("subjuntivo", "presente"): ["tenha", "tenhas", "tenha", "tenhamos", "tenhais", "tenham"],
    ("subjuntivo", "imperfeito"): ["tivesse", "tivesses", "tivesse", "tivéssemos", "tivésseis", "tivessem"],
    ("subjuntivo", "futuro"): ["tiver", "tiveres", "tiver", "tivermos", "tiverdes", "tiverem"],
}


def pt_regular(inf):
    end = inf[-2:]
    stem = inf[:-2]
    out = {}
    pres = {
        "ar": ["o", "as", "a", "amos", "ais", "am"],
        "er": ["o", "es", "e", "emos", "eis", "em"],
        "ir": ["o", "es", "e", "imos", "is", "em"],
    }[end]
    out[("indicativo", "presente")] = [stem + e for e in pres]
    impf = (["ava", "avas", "ava", "ávamos", "áveis", "avam"] if end == "ar"
            else ["ia", "ias", "ia", "íamos", "íeis", "iam"])
    out[("indicativo", "imperfeito")] = [stem + e for e in impf]
    perf = {
        "ar": ["ei", "aste", "ou", "amos", "astes", "aram"],
        "er": ["i", "este", "eu", "emos", "estes", "eram"],
        "ir": ["i", "iste", "iu", "imos", "istes", "iram"],
    }[end]
    perf_f = [stem + e for e in perf]
    out[("indicativo", "perfeito")] = perf_f
    mqp = {
        "ar": ["ara", "aras", "ara", "áramos", "áreis", "aram"],
        "er": ["era", "eras", "era", "êramos", "êreis", "eram"],
        "ir": ["ira", "iras", "ira", "íramos", "íreis", "iram"],
    }[end]
    out[("indicativo", "mais_que_perfeito")] = [stem + e for e in mqp]
    out[("indicativo", "futuro")] = [inf + e for e in ["ei", "ás", "á", "emos", "eis", "ão"]]
    out[("condicional", "presente")] = [inf + e for e in ["ia", "ias", "ia", "íamos", "íeis", "iam"]]
    subj = (["e", "es", "e", "emos", "eis", "em"] if end == "ar"
            else ["a", "as", "a", "amos", "ais", "am"])
    subj_f = [stem + e for e in subj]
    out[("subjuntivo", "presente")] = subj_f
    base = perf_f[5][:-3]  # falaram -> fala ; comeram -> come ; partiram -> parti
    si = [base + e for e in ["sse", "sses", "sse", "ssemos", "sseis", "ssem"]]
    si[3] = accent_last_vowel(base, _ACC_PT) + "ssemos"
    si[4] = accent_last_vowel(base, _ACC_PT) + "sseis"
    out[("subjuntivo", "imperfeito")] = si
    out[("subjuntivo", "futuro")] = [inf + e for e in ["", "es", "", "mos", "des", "em"]]
    ger = stem + {"ar": "ando", "er": "endo", "ir": "indo"}[end]
    part = stem + ("ado" if end == "ar" else "ido")
    out[("nonfinite", "infinitivo")] = inf
    out[("nonfinite", "infinitivo_compuesto")] = "ter " + part
    out[("nonfinite", "gerundio")] = ger
    out[("nonfinite", "participio")] = part
    out[("nonfinite", "infinitivo_pessoal")] = [inf + e for e in ["", "es", "", "mos", "des", "em"]]
    out[("indicativo", "perfeito_composto")] = [t + " " + part for t in TER[("indicativo", "presente")]]
    out[("indicativo", "mq_perfeito_composto")] = [t + " " + part for t in TER[("indicativo", "imperfeito")]]
    out[("indicativo", "futuro_composto")] = [t + " " + part for t in TER[("indicativo", "futuro")]]
    out[("condicional", "composto")] = [t + " " + part for t in TER[("condicional", "presente")]]
    out[("subjuntivo", "perfeito")] = [t + " " + part for t in TER[("subjuntivo", "presente")]]
    out[("subjuntivo", "mais_que_perfeito")] = [t + " " + part for t in TER[("subjuntivo", "imperfeito")]]
    out[("subjuntivo", "futuro_composto")] = [t + " " + part for t in TER[("subjuntivo", "futuro")]]
    vos = stem + {"ar": "ai", "er": "ei", "ir": "i"}[end]
    out[("imperativo", "afirmativo")] = [out[("indicativo", "presente")][2], subj_f[2], subj_f[3], vos, subj_f[5]]
    out[("imperativo", "negativo")] = ["não " + subj_f[1], "não " + subj_f[2], "não " + subj_f[3],
                                       "não " + subj_f[4], "não " + subj_f[5]]
    return out


# ---------------------------------------------------------------- FRENCH
AVOIR = {
    ("indicatif", "present"): ["ai", "as", "a", "avons", "avez", "ont"],
    ("indicatif", "imparfait"): ["avais", "avais", "avait", "avions", "aviez", "avaient"],
    ("indicatif", "passe_simple"): ["eus", "eus", "eut", "eûmes", "eûtes", "eurent"],
    ("indicatif", "futur"): ["aurai", "auras", "aura", "aurons", "aurez", "auront"],
    ("conditionnel", "present"): ["aurais", "aurais", "aurait", "aurions", "auriez", "auraient"],
    ("subjonctif", "present"): ["aie", "aies", "ait", "ayons", "ayez", "aient"],
    ("subjonctif", "imparfait"): ["eusse", "eusses", "eût", "eussions", "eussiez", "eussent"],
    ("imperatif", "present"): ["aie", "ayons", "ayez"],
}
ETRE = {
    ("indicatif", "present"): ["suis", "es", "est", "sommes", "êtes", "sont"],
    ("indicatif", "imparfait"): ["étais", "étais", "était", "étions", "étiez", "étaient"],
    ("indicatif", "passe_simple"): ["fus", "fus", "fut", "fûmes", "fûtes", "furent"],
    ("indicatif", "futur"): ["serai", "seras", "sera", "serons", "serez", "seront"],
    ("conditionnel", "present"): ["serais", "serais", "serait", "serions", "seriez", "seraient"],
    ("subjonctif", "present"): ["sois", "sois", "soit", "soyons", "soyez", "soient"],
    ("subjonctif", "imparfait"): ["fusse", "fusses", "fût", "fussions", "fussiez", "fussent"],
    ("imperatif", "present"): ["sois", "soyons", "soyez"],
}

_IMPF = ["ais", "ais", "ait", "ions", "iez", "aient"]
_FUT = ["ai", "as", "a", "ons", "ez", "ont"]
_COND = ["ais", "ais", "ait", "ions", "iez", "aient"]


def fr_group(inf):
    if inf.endswith("er"):
        return "er"
    if inf.endswith("oir"):
        return "oir"
    if inf.endswith("ir"):
        return "ir"
    if inf.endswith("re"):
        return "re"
    return "er"


def fr_regular(inf, aux="avoir"):
    """Regular reference paradigm. -er = parler, -ir = finir, -re = vendre,
    -oir = recevoir. Used as the diff reference for irregular highlighting."""
    g = fr_group(inf)
    out = {}
    if g == "er":
        stem = inf[:-2]
        pres = [stem + e for e in ["e", "es", "e", "ons", "ez", "ent"]]
        impf = [stem + e for e in _IMPF]
        ps = [stem + e for e in ["ai", "as", "a", "âmes", "âtes", "èrent"]]
        futstem = inf
        subj = [stem + e for e in ["e", "es", "e", "ions", "iez", "ent"]]
        subji = [stem + e for e in ["asse", "asses", "ât", "assions", "assiez", "assent"]]
        imp = [pres[1 - 1], pres[3], pres[4]]  # e, ons, ez
        imp = [stem + "e", stem + "ons", stem + "ez"]
        pp = stem + "é"
        ppr = stem + "ant"
    elif g == "ir":
        stem = inf[:-2]
        pres = [stem + e for e in ["is", "is", "it", "issons", "issez", "issent"]]
        impf = [stem + "iss" + e for e in ["ais", "ais", "ait", "ions", "iez", "aient"]]
        impf = [stem + e for e in ["issais", "issais", "issait", "issions", "issiez", "issaient"]]
        ps = [stem + e for e in ["is", "is", "it", "îmes", "îtes", "irent"]]
        futstem = inf
        subj = [stem + e for e in ["isse", "isses", "isse", "issions", "issiez", "issent"]]
        subji = [stem + e for e in ["isse", "isses", "ît", "issions", "issiez", "issent"]]
        imp = [stem + "is", stem + "issons", stem + "issez"]
        pp = stem + "i"
        ppr = stem + "issant"
    elif g == "re":
        stem = inf[:-2]
        pres = [stem + "s", stem + "s", stem, stem + "ons", stem + "ez", stem + "ent"]
        impf = [stem + e for e in _IMPF]
        ps = [stem + e for e in ["is", "is", "it", "îmes", "îtes", "irent"]]
        futstem = inf[:-1]
        subj = [stem + e for e in ["e", "es", "e", "ions", "iez", "ent"]]
        subji = [stem + e for e in ["isse", "isses", "ît", "issions", "issiez", "issent"]]
        imp = [stem + "s", stem + "ons", stem + "ez"]
        pp = stem + "u"
        ppr = stem + "ant"
    else:  # oir, recevoir pattern; s1 = stem without final 'evoir' vowel cluster handling
        s1 = inf[:-4]  # recevoir -> rece ; devoir -> dev ; pouvoir -> pouv (irregular anyway)
        pres = [s1 + "çois", s1 + "çois", s1 + "çoit", s1 + "cevons", s1 + "cevez", s1 + "çoivent"]
        impf = [s1 + "cev" + e for e in ["ais", "ais", "ait", "ions", "iez", "aient"]]
        ps = [s1 + e for e in ["çus", "çus", "çut", "çûmes", "çûtes", "çurent"]]
        futstem = s1 + "cevr"
        subj = [s1 + "çoive", s1 + "çoives", s1 + "çoive", s1 + "cevions", s1 + "ceviez", s1 + "çoivent"]
        subji = [s1 + e for e in ["çusse", "çusses", "çût", "çussions", "çussiez", "çussent"]]
        imp = [pres[0], pres[3], pres[4]]
        pp = s1 + "çu"
        ppr = s1 + "cevant"
    fut = [futstem + e for e in _FUT]
    cond = [futstem + e for e in _COND]
    out[("indicatif", "present")] = pres
    out[("indicatif", "imparfait")] = impf
    out[("indicatif", "passe_simple")] = ps
    out[("indicatif", "futur")] = fut
    out[("conditionnel", "present")] = cond
    out[("subjonctif", "present")] = subj
    out[("subjonctif", "imparfait")] = subji
    out[("imperatif", "present")] = imp
    out[("nonfinite", "infinitif")] = inf
    out[("nonfinite", "participe_present")] = ppr
    out[("nonfinite", "participe_passe")] = [pp, pp + "s", pp + "e", pp + "es"]
    out[("nonfinite", "gerondif")] = "en " + ppr
    auxp = AVOIR if aux == "avoir" else ETRE
    out[("nonfinite", "infinitif_passe")] = ("avoir " if aux == "avoir" else "être ") + pp
    out[("indicatif", "passe_compose")] = [a + " " + pp for a in auxp[("indicatif", "present")]]
    out[("indicatif", "plus_que_parfait")] = [a + " " + pp for a in auxp[("indicatif", "imparfait")]]
    out[("indicatif", "passe_anterieur")] = [a + " " + pp for a in auxp[("indicatif", "passe_simple")]]
    out[("indicatif", "futur_anterieur")] = [a + " " + pp for a in auxp[("indicatif", "futur")]]
    out[("conditionnel", "passe")] = [a + " " + pp for a in auxp[("conditionnel", "present")]]
    out[("subjonctif", "passe")] = [a + " " + pp for a in auxp[("subjonctif", "present")]]
    out[("subjonctif", "plus_que_parfait")] = [a + " " + pp for a in auxp[("subjonctif", "imparfait")]]
    out[("imperatif", "passe")] = [a + " " + pp for a in auxp[("imperatif", "present")]]
    return out


REGULAR = {"es": es_regular, "fr": fr_regular, "pt": pt_regular}
