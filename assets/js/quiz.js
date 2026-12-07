/* Verb Conjugator — quiz / tutor mode (client-side).
   Questions are generated ONLY from the site's own verified tables:
   build.py emits /{lang}/quiz-data.json straight from data/verbs_{lang}.json
   (the same records the verb pages render). This file never invents a form:
   every answer it shows is a table cell, verbatim.
   Score + streak live in localStorage only, and the page says so. */
(function () {
  "use strict";

  /* The quiz tense set per language: present indicative + one past.
     Keys must match the dataset's "mood|tense" keys exactly. */
  var QUIZ_TENSES = {
    es: ["indicativo|presente", "indicativo|preterito"],
    fr: ["indicatif|present", "indicatif|passe_compose"],
    pt: ["indicativo|presente", "indicativo|perfeito"]
  };

  function normalizeAnswer(s) {
    return String(s == null ? "" : s).trim().toLowerCase().replace(/\s+/g, " ");
  }
  function foldAccents(s) {
    return s.normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
  /* "correct" = exact form (case/space-insensitive); "accent" = right form,
     wrong/missing accents — counted as a miss, with the exact form shown. */
  function checkAnswer(input, answer) {
    var a = normalizeAnswer(input), b = normalizeAnswer(answer);
    if (!a) return "wrong";
    if (a === b) return "correct";
    if (foldAccents(a) === foldAccents(b)) return "accent";
    return "wrong";
  }

  /* verbs: [{i: infinitive, r: regular bool, f: {"mood|tense": [forms]}}]
     opts: {tenses: [keys], regularOnly: bool, verb: infinitive|null}
     Returns flat slots [{inf, tense, forms}] to draw questions from. */
  function buildPool(verbs, opts) {
    var pool = [];
    verbs.forEach(function (v) {
      if (opts.verb && v.i !== opts.verb) return;
      if (opts.regularOnly && !v.r) return;
      opts.tenses.forEach(function (t) {
        var forms = v.f && v.f[t];
        if (Array.isArray(forms) && forms.length) {
          pool.push({ inf: v.i, tense: t, forms: forms });
        }
      });
    });
    return pool;
  }

  function makeQuestion(pool, rng) {
    if (!pool.length) return null;
    var slot = pool[Math.floor(rng() * pool.length)];
    var person = Math.floor(rng() * slot.forms.length);
    return { inf: slot.inf, tense: slot.tense, person: person, answer: slot.forms[person] };
  }

  /* ---- stats: {answered, correct, streak, best} in localStorage ---- */
  function emptyStats() { return { answered: 0, correct: 0, streak: 0, best: 0 }; }
  function applyResult(stats, ok) {
    var s = { answered: stats.answered + 1, correct: stats.correct + (ok ? 1 : 0),
              streak: ok ? stats.streak + 1 : 0, best: stats.best };
    if (s.streak > s.best) s.best = s.streak;
    return s;
  }
  function statsKey(lang) { return "vc-quiz-" + lang; }
  function loadStats(storage, lang) {
    try {
      var raw = storage.getItem(statsKey(lang));
      if (!raw) return emptyStats();
      var s = JSON.parse(raw);
      return { answered: +s.answered || 0, correct: +s.correct || 0,
               streak: +s.streak || 0, best: +s.best || 0 };
    } catch (err) { return emptyStats(); }
  }
  function saveStats(storage, lang, stats) {
    try { storage.setItem(statsKey(lang), JSON.stringify(stats)); } catch (err) { /* private mode */ }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { QUIZ_TENSES: QUIZ_TENSES, normalizeAnswer: normalizeAnswer,
                       checkAnswer: checkAnswer, buildPool: buildPool,
                       makeQuestion: makeQuestion, emptyStats: emptyStats,
                       applyResult: applyResult, loadStats: loadStats, saveStats: saveStats };
  }

  /* ---------------- browser UI ---------------- */
  if (typeof document === "undefined") return;
  document.addEventListener("DOMContentLoaded", function () {
    var box = document.querySelector("[data-quiz]");
    if (!box || typeof window === "undefined" || !window.VCQ) return;
    var cfg = window.VCQ, lang = cfg.lang, S = cfg.strings;
    function $(sel) { return box.querySelector(sel); }
    function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
    function fill(tpl, map) {
      return tpl.replace(/\{(\w)\}/g, function (_, k) { return map[k] != null ? map[k] : _; });
    }
    var stats = loadStats(window.localStorage, lang);
    var session = { answered: 0, correct: 0 };
    var data = null, pool = [], current = null, answered = false;

    var seed = new URLSearchParams(location.search).get("verb");
    if (seed) {
      seed = seed.trim().toLowerCase();
      var banner = $("[data-quiz-seeded]");
      banner.hidden = false;
      banner.innerHTML = esc(fill(S.seeded, { v: seed })) + " " +
        '<a href="/' + lang + "/" + esc(seed) + '/">' + esc(S.tableLink) + "</a> · " +
        '<a href="/' + lang + '/quiz/">' + esc(S.allLink) + "</a>";
    }

    function renderStats() {
      $("[data-quiz-stats]").textContent =
        fill(S.score, { c: session.correct, n: session.answered }) + " · " +
        fill(S.streak, { s: stats.streak }) + " · " +
        fill(S.best, { b: stats.best, c: stats.correct, n: stats.answered });
    }
    function ensure() {
      if (data) return Promise.resolve(data);
      return fetch("/" + lang + "/quiz-data.json")
        .then(function (r) { return r.json(); })
        .then(function (j) { data = j.verbs || []; return data; })
        .catch(function () { data = []; return data; });
    }
    function selectedTenses() {
      var out = [];
      box.querySelectorAll("[data-quiz-tense]").forEach(function (cb) { if (cb.checked) out.push(cb.value); });
      return out;
    }
    function next() {
      current = makeQuestion(pool, Math.random);
      answered = false;
      if (!current) return;
      $("[data-quiz-verb]").textContent = current.inf;
      $("[data-quiz-meta]").textContent =
        (cfg.tenseLabels[current.tense] || current.tense) + " · " + cfg.persons[current.person];
      var input = $("[data-quiz-input]");
      input.value = ""; input.disabled = false;
      $("[data-quiz-check]").hidden = false;
      $("[data-quiz-next]").hidden = true;
      $("[data-quiz-feedback]").textContent = "";
      $("[data-quiz-feedback]").className = "quiz-feedback";
      input.focus();
    }
    function start() {
      var tenses = selectedTenses();
      var fb = $("[data-quiz-feedback]");
      if (!tenses.length) { fb.textContent = S.empty; fb.className = "quiz-feedback bad"; return; }
      var mode = box.querySelector("[name='quiz-mode']:checked");
      ensure().then(function (verbs) {
        pool = buildPool(verbs, { tenses: tenses, regularOnly: !!(mode && mode.value === "regular"),
                                  verb: seed || null });
        if (seed && !pool.length) { pool = buildPool(verbs, { tenses: tenses, regularOnly: false, verb: null }); seed = null; }
        $("[data-quiz-play]").hidden = false;
        renderStats();
        next();
      });
    }
    function check() {
      if (!current || answered) return;
      answered = true;
      var res = checkAnswer($("[data-quiz-input]").value, current.answer);
      var ok = res === "correct";
      stats = applyResult(stats, ok);
      saveStats(window.localStorage, lang, stats);
      session.answered++; if (ok) session.correct++;
      var fb = $("[data-quiz-feedback]");
      if (res === "correct") { fb.textContent = S.correct; fb.className = "quiz-feedback ok"; }
      else if (res === "accent") { fb.textContent = fill(S.accent, { a: current.answer }); fb.className = "quiz-feedback bad"; }
      else { fb.textContent = fill(S.wrong, { a: current.answer }); fb.className = "quiz-feedback bad"; }
      $("[data-quiz-input]").disabled = true;
      $("[data-quiz-check]").hidden = true;
      $("[data-quiz-next]").hidden = false;
      $("[data-quiz-next]").focus();
      renderStats();
    }
    $("[data-quiz-start]").addEventListener("click", start);
    $("[data-quiz-check]").addEventListener("click", check);
    $("[data-quiz-next]").addEventListener("click", next);
    $("[data-quiz-input]").addEventListener("keydown", function (ev) {
      if (ev.key === "Enter") { ev.preventDefault(); if (answered) next(); else check(); }
    });
    renderStats();
  });
})();
