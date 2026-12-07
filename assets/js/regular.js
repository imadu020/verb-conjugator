/* Verb Conjugator — regular-pattern conjugator (client-side).
   Mirrors tools/paradigms.py exactly; tests/regular.test.mjs asserts the two
   agree with the shipped dataset for known-regular verbs.
   IMPORTANT: this conjugates the REGULAR pattern for the verb's ending.
   Stem-changing and irregular verbs (ser, tener, être, fazer…) have their
   own pages — the tool says so wherever it appears. */
(function () {
  "use strict";

  var ACC = { a: "á", e: "é", i: "í", o: "ó", u: "ú" };
  var ACC_PT = { a: "á", e: "ê", i: "í", o: "ô", u: "ú" };
  function accentLast(s, table) {
    for (var i = s.length - 1; i >= 0; i--) {
      if (table[s[i]]) return s.slice(0, i) + table[s[i]] + s.slice(i + 1);
    }
    return s;
  }
  function mapEnds(stem, ends) { return ends.map(function (e) { return stem + e; }); }
  function addPart(forms, part) { return forms.map(function (f) { return f + " " + part; }); }

  /* ---------------- Spanish ---------------- */
  var HABER = {
    pres: ["he", "has", "ha", "hemos", "habéis", "han"],
    impf: ["había", "habías", "había", "habíamos", "habíais", "habían"],
    fut: ["habré", "habrás", "habrá", "habremos", "habréis", "habrán"],
    cond: ["habría", "habrías", "habría", "habríamos", "habríais", "habrían"],
    subj: ["haya", "hayas", "haya", "hayamos", "hayáis", "hayan"]
  };
  function esRegular(inf) {
    var end = inf.slice(-2), stem = inf.slice(0, -2), o = {};
    var presE = { ar: ["o", "as", "a", "amos", "áis", "an"], er: ["o", "es", "e", "emos", "éis", "en"], ir: ["o", "es", "e", "imos", "ís", "en"] }[end];
    o["indicativo|presente"] = mapEnds(stem, presE);
    o["indicativo|imperfecto"] = mapEnds(stem, end === "ar" ? ["aba", "abas", "aba", "ábamos", "abais", "aban"] : ["ía", "ías", "ía", "íamos", "íais", "ían"]);
    o["indicativo|preterito"] = mapEnds(stem, end === "ar" ? ["é", "aste", "ó", "amos", "asteis", "aron"] : ["í", "iste", "ió", "imos", "isteis", "ieron"]);
    o["indicativo|futuro"] = mapEnds(inf, ["é", "ás", "á", "emos", "éis", "án"]);
    o["condicional|simple"] = mapEnds(inf, ["ía", "ías", "ía", "íamos", "íais", "ían"]);
    var subj = mapEnds(stem, end === "ar" ? ["e", "es", "e", "emos", "éis", "en"] : ["a", "as", "a", "amos", "áis", "an"]);
    o["subjuntivo|presente"] = subj;
    var base = o["indicativo|preterito"][5].slice(0, -3);
    var ra = mapEnds(base, ["ra", "ras", "ra", "ramos", "rais", "ran"]); ra[3] = accentLast(base, ACC) + "ramos";
    o["subjuntivo|imperfecto_ra"] = ra;
    var se = mapEnds(base, ["se", "ses", "se", "semos", "seis", "sen"]); se[3] = accentLast(base, ACC) + "semos";
    o["subjuntivo|imperfecto_se"] = se;
    var ger = stem + (end === "ar" ? "ando" : "iendo");
    var part = stem + (end === "ar" ? "ado" : "ido");
    o["nonfinite|gerundio"] = ger;
    o["nonfinite|participio"] = part;
    o["indicativo|perfecto"] = addPart(HABER.pres, part);
    o["indicativo|pluscuamperfecto"] = addPart(HABER.impf, part);
    o["indicativo|futuro_perfecto"] = addPart(HABER.fut, part);
    o["condicional|perfecto"] = addPart(HABER.cond, part);
    o["subjuntivo|perfecto"] = addPart(HABER.subj, part);
    var vos = stem + { ar: "ad", er: "ed", ir: "id" }[end];
    o["imperativo|afirmativo"] = [o["indicativo|presente"][2], subj[2], subj[3], vos, subj[5]];
    o["imperativo|negativo"] = ["no " + subj[1], "no " + subj[2], "no " + subj[3], "no " + subj[4], "no " + subj[5]];
    return o;
  }

  /* ---------------- Portuguese ---------------- */
  var TER = {
    pres: ["tenho", "tens", "tem", "temos", "tendes", "têm"],
    impf: ["tinha", "tinhas", "tinha", "tínhamos", "tínheis", "tinham"],
    fut: ["terei", "terás", "terá", "teremos", "tereis", "terão"],
    cond: ["teria", "terias", "teria", "teríamos", "teríeis", "teriam"],
    subj: ["tenha", "tenhas", "tenha", "tenhamos", "tenhais", "tenham"],
    subji: ["tivesse", "tivesses", "tivesse", "tivéssemos", "tivésseis", "tivessem"],
    subjf: ["tiver", "tiveres", "tiver", "tivermos", "tiverdes", "tiverem"]
  };
  function ptRegular(inf) {
    var end = inf.slice(-2), stem = inf.slice(0, -2), o = {};
    var presE = { ar: ["o", "as", "a", "amos", "ais", "am"], er: ["o", "es", "e", "emos", "eis", "em"], ir: ["o", "es", "e", "imos", "is", "em"] }[end];
    o["indicativo|presente"] = mapEnds(stem, presE);
    o["indicativo|imperfeito"] = mapEnds(stem, end === "ar" ? ["ava", "avas", "ava", "ávamos", "áveis", "avam"] : ["ia", "ias", "ia", "íamos", "íeis", "iam"]);
    var perfE = { ar: ["ei", "aste", "ou", "amos", "astes", "aram"], er: ["i", "este", "eu", "emos", "estes", "eram"], ir: ["i", "iste", "iu", "imos", "istes", "iram"] }[end];
    var perf = mapEnds(stem, perfE);
    o["indicativo|perfeito"] = perf;
    var mqpE = { ar: ["ara", "aras", "ara", "áramos", "áreis", "aram"], er: ["era", "eras", "era", "êramos", "êreis", "eram"], ir: ["ira", "iras", "ira", "íramos", "íreis", "iram"] }[end];
    o["indicativo|mais_que_perfeito"] = mapEnds(stem, mqpE);
    o["indicativo|futuro"] = mapEnds(inf, ["ei", "ás", "á", "emos", "eis", "ão"]);
    o["condicional|presente"] = mapEnds(inf, ["ia", "ias", "ia", "íamos", "íeis", "iam"]);
    var subj = mapEnds(stem, end === "ar" ? ["e", "es", "e", "emos", "eis", "em"] : ["a", "as", "a", "amos", "ais", "am"]);
    o["subjuntivo|presente"] = subj;
    var base = perf[5].slice(0, -3);
    var si = mapEnds(base, ["sse", "sses", "sse", "ssemos", "sseis", "ssem"]); si[3] = accentLast(base, ACC_PT) + "ssemos"; si[4] = accentLast(base, ACC_PT) + "sseis";
    o["subjuntivo|imperfeito"] = si;
    o["subjuntivo|futuro"] = mapEnds(inf, ["", "es", "", "mos", "des", "em"]);
    var ger = stem + { ar: "ando", er: "endo", ir: "indo" }[end];
    var part = stem + (end === "ar" ? "ado" : "ido");
    o["nonfinite|gerundio"] = ger;
    o["nonfinite|participio"] = part;
    o["nonfinite|infinitivo_pessoal"] = mapEnds(inf, ["", "es", "", "mos", "des", "em"]);
    o["indicativo|perfeito_composto"] = addPart(TER.pres, part);
    o["indicativo|mq_perfeito_composto"] = addPart(TER.impf, part);
    o["indicativo|futuro_composto"] = addPart(TER.fut, part);
    o["condicional|composto"] = addPart(TER.cond, part);
    o["subjuntivo|perfeito"] = addPart(TER.subj, part);
    o["subjuntivo|mais_que_perfeito"] = addPart(TER.subji, part);
    o["subjuntivo|futuro_composto"] = addPart(TER.subjf, part);
    var vos = stem + { ar: "ai", er: "ei", ir: "i" }[end];
    o["imperativo|afirmativo"] = [o["indicativo|presente"][2], subj[2], subj[3], vos, subj[5]];
    o["imperativo|negativo"] = ["não " + subj[1], "não " + subj[2], "não " + subj[3], "não " + subj[4], "não " + subj[5]];
    return o;
  }

  /* ---------------- French (avoir pattern) ---------------- */
  var AVOIR = {
    pres: ["ai", "as", "a", "avons", "avez", "ont"],
    impf: ["avais", "avais", "avait", "avions", "aviez", "avaient"],
    ps: ["eus", "eus", "eut", "eûmes", "eûtes", "eurent"],
    fut: ["aurai", "auras", "aura", "aurons", "aurez", "auront"],
    cond: ["aurais", "aurais", "aurait", "aurions", "auriez", "auraient"],
    subj: ["aie", "aies", "ait", "ayons", "ayez", "aient"],
    subji: ["eusse", "eusses", "eût", "eussions", "eussiez", "eussent"],
    imp: ["aie", "ayons", "ayez"]
  };
  var IMPF = ["ais", "ais", "ait", "ions", "iez", "aient"];
  function frRegular(inf) {
    var o = {}, stem, pres, impf, ps, futstem, subj, subji, imp, pp, ppr;
    if (inf.slice(-2) === "er") {
      stem = inf.slice(0, -2);
      pres = mapEnds(stem, ["e", "es", "e", "ons", "ez", "ent"]);
      impf = mapEnds(stem, IMPF);
      ps = mapEnds(stem, ["ai", "as", "a", "âmes", "âtes", "èrent"]);
      futstem = inf;
      subj = mapEnds(stem, ["e", "es", "e", "ions", "iez", "ent"]);
      subji = mapEnds(stem, ["asse", "asses", "ât", "assions", "assiez", "assent"]);
      imp = [stem + "e", stem + "ons", stem + "ez"];
      pp = stem + "é"; ppr = stem + "ant";
    } else if (inf.slice(-2) === "ir") {
      stem = inf.slice(0, -2);
      pres = mapEnds(stem, ["is", "is", "it", "issons", "issez", "issent"]);
      impf = mapEnds(stem, ["issais", "issais", "issait", "issions", "issiez", "issaient"]);
      ps = mapEnds(stem, ["is", "is", "it", "îmes", "îtes", "irent"]);
      futstem = inf;
      subj = mapEnds(stem, ["isse", "isses", "isse", "issions", "issiez", "issent"]);
      subji = mapEnds(stem, ["isse", "isses", "ît", "issions", "issiez", "issent"]);
      imp = [stem + "is", stem + "issons", stem + "issez"];
      pp = stem + "i"; ppr = stem + "issant";
    } else if (inf.slice(-2) === "re") {
      stem = inf.slice(0, -2);
      pres = [stem + "s", stem + "s", stem, stem + "ons", stem + "ez", stem + "ent"];
      impf = mapEnds(stem, IMPF);
      ps = mapEnds(stem, ["is", "is", "it", "îmes", "îtes", "irent"]);
      futstem = inf.slice(0, -1);
      subj = mapEnds(stem, ["e", "es", "e", "ions", "iez", "ent"]);
      subji = mapEnds(stem, ["isse", "isses", "ît", "issions", "issiez", "issent"]);
      imp = [stem + "s", stem + "ons", stem + "ez"];
      pp = stem + "u"; ppr = stem + "ant";
    } else { /* -oir, recevoir pattern */
      var s1 = inf.slice(0, -4);
      pres = [s1 + "çois", s1 + "çois", s1 + "çoit", s1 + "cevons", s1 + "cevez", s1 + "çoivent"];
      impf = mapEnds(s1 + "cev", IMPF);
      ps = mapEnds(s1, ["çus", "çus", "çut", "çûmes", "çûtes", "çurent"]);
      futstem = s1 + "cevr";
      subj = [s1 + "çoive", s1 + "çoives", s1 + "çoive", s1 + "cevions", s1 + "ceviez", s1 + "çoivent"];
      subji = mapEnds(s1, ["çusse", "çusses", "çût", "çussions", "çussiez", "çussent"]);
      imp = [pres[0], pres[3], pres[4]];
      pp = s1 + "çu"; ppr = s1 + "cevant";
    }
    o["indicatif|present"] = pres;
    o["indicatif|imparfait"] = impf;
    o["indicatif|passe_simple"] = ps;
    o["indicatif|futur"] = mapEnds(futstem, ["ai", "as", "a", "ons", "ez", "ont"]);
    o["conditionnel|present"] = mapEnds(futstem, IMPF);
    o["subjonctif|present"] = subj;
    o["subjonctif|imparfait"] = subji;
    o["imperatif|present"] = imp;
    o["nonfinite|participe_present"] = ppr;
    o["nonfinite|participe_passe"] = [pp, pp + "s", pp + "e", pp + "es"];
    o["indicatif|passe_compose"] = addPart(AVOIR.pres, pp);
    o["indicatif|plus_que_parfait"] = addPart(AVOIR.impf, pp);
    o["indicatif|passe_anterieur"] = addPart(AVOIR.ps, pp);
    o["indicatif|futur_anterieur"] = addPart(AVOIR.fut, pp);
    o["conditionnel|passe"] = addPart(AVOIR.cond, pp);
    o["subjonctif|passe"] = addPart(AVOIR.subj, pp);
    o["subjonctif|plus_que_parfait"] = addPart(AVOIR.subji, pp);
    o["imperatif|passe"] = addPart(AVOIR.imp, pp);
    return o;
  }

  function conjugateRegular(lang, inf) {
    inf = (inf || "").trim().toLowerCase();
    if (lang === "es") {
      if (!/(ar|er|ir)$/.test(inf) || inf.length < 3) return null;
      return esRegular(inf);
    }
    if (lang === "pt") {
      if (!/(ar|er|ir)$/.test(inf) || inf.length < 3) return null;
      return ptRegular(inf);
    }
    if (lang === "fr") {
      if (!/(er|ir|re|oir)$/.test(inf) || inf.length < 3) return null;
      return frRegular(inf);
    }
    return null;
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { conjugateRegular: conjugateRegular };
  }

  /* ---------------- browser wiring ---------------- */
  if (typeof document === "undefined") return;
  document.addEventListener("DOMContentLoaded", function () {
    var box = document.querySelector("[data-regular-tool]");
    if (!box) return;
    var lang = box.getAttribute("data-regular-tool");
    var cfg = window.VC || {};
    var persons = cfg.persons || [], impPersons = cfg.impPersons || [];
    var labels = cfg.tenseLabels || {};
    var moodOrder = cfg.moodOrder || [];
    var input = box.querySelector("[data-reg-input]");
    var btn = box.querySelector("[data-reg-btn]");
    var out = box.querySelector("[data-reg-out]");
    function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
    function table(key, forms) {
      var rows = persons;
      if (key.indexOf("imperativo|") === 0 || key.indexOf("imperatif|") === 0) rows = impPersons;
      if (key === "nonfinite|infinitivo_pessoal") rows = persons;
      if (key === "nonfinite|participe_passe") rows = ["m. sg.", "m. pl.", "f. sg.", "f. pl."];
      var body = "";
      if (Array.isArray(forms)) {
        for (var i = 0; i < forms.length; i++) {
          body += "<tr><th>" + esc(rows[i] || "") + "</th><td>" + esc(forms[i]) + "</td></tr>";
        }
      } else {
        body = "<tr><td>" + esc(String(forms)) + "</td></tr>";
      }
      var label = labels[key] || key;
      return '<div class="tense-card"><h3>' + esc(label) + '</h3><table class="conj">' + body + "</table></div>";
    }
    function run() {
      var inf = input.value.trim().toLowerCase();
      var res = conjugateRegular(lang, inf);
      if (!res) { out.innerHTML = '<p class="dict-status">' + esc(box.getAttribute("data-reg-error") || "—") + "</p>"; return; }
      var html = "";
      moodOrder.forEach(function (mood) {
        var keys = Object.keys(res).filter(function (k) { return k.indexOf(mood + "|") === 0; });
        if (!keys.length) return;
        html += '<h3 class="mood-title">' + esc(cfg.moodLabels[mood] || mood) + "</h3>" +
          '<div class="tense-grid">' + keys.map(function (k) { return table(k, res[k]); }).join("") + "</div>";
      });
      out.innerHTML = html;
    }
    btn.addEventListener("click", run);
    input.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); run(); } });
    var pre = new URLSearchParams(location.search).get("v");
    if (pre) { input.value = pre; run(); }
  });
})();
