/* Verb Conjugator — quiz / tutor mode (client-side).
   Questions are generated ONLY from the site's own verified tables:
   build.py emits /{lang}/quiz-data.json straight from data/verbs_{lang}.json
   (the same records the verb pages render). This file never invents a form:
   every answer it shows is a table cell, verbatim.

   Wave A (Beyond Winners, analogue: Tano — "skips the words you know"):
   - Leitner spaced repetition: every answer moves that verb-form card
     between boxes 1-5 in localStorage; the session builder draws due cards
     first, then new ones. Proven forms are not asked again until their
     interval expires (box 2: +2 days, box 3: +5 days, box 4: +12 days,
     box 5: mastered / retired).
   - Exam-style timed sets: 20 questions, a per-question timer, and no
     verdict of any kind until the set is submitted at the end.
   Score, streak, cards and history live in localStorage only. */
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

  /* ================= Leitner spaced repetition =================
     A card is one verb-form: key "infinitive|mood|tense|personIndex".
     Card record: {b: box 1..5, due: epoch ms (null = retired, box 5),
                   n: times attempted, last: epoch ms of last attempt}.
     Intervals: box 1 -> due now (next session), box 2 -> +2 days,
     box 3 -> +5 days, box 4 -> +12 days, box 5 -> mastered, retired. */
  var DAY_MS = 86400000;
  var BOX_INTERVAL_DAYS = { 1: 0, 2: 2, 3: 5, 4: 12, 5: null };

  function cardKey(q) { return q.inf + "|" + q.tense + "|" + q.person; }

  function applyCard(cards, key, ok, nowMs) {
    var out = {}, k;
    for (k in cards) if (Object.prototype.hasOwnProperty.call(cards, k)) out[k] = cards[k];
    var prev = out[key] || null;
    var prevBox = prev && prev.b >= 1 ? prev.b : 1;
    var box = ok ? Math.min(5, prevBox + 1) : 1;
    /* a brand-new card answered right on first sight has only been seen
       once: it lands in box 2 via the same advance (prevBox defaults 1) */
    var days = BOX_INTERVAL_DAYS[box];
    out[key] = { b: box, due: days === null ? null : nowMs + days * DAY_MS,
                 n: (prev ? prev.n || 0 : 0) + 1, last: nowMs };
    return out;
  }

  function isDue(card, nowMs) {
    if (!card) return false;              /* no card = new, not "due" */
    if (card.due === null) return false;  /* box 5: retired */
    return nowMs >= card.due;
  }

  function cardsKey(lang) { return "vc-cards-" + lang; }
  function loadCards(storage, lang) {
    try {
      var raw = storage.getItem(cardsKey(lang));
      if (!raw) return {};
      var c = JSON.parse(raw);
      return c && typeof c === "object" && !Array.isArray(c) ? c : {};
    } catch (err) { return {}; }
  }
  function saveCards(storage, lang, cards) {
    try { storage.setItem(cardsKey(lang), JSON.stringify(cards)); } catch (err) { /* private mode */ }
  }

  function shuffle(arr, rng) {
    for (var i = arr.length - 1; i > 0; i--) {
      var j = Math.floor(rng() * (i + 1)), t = arr[i]; arr[i] = arr[j]; arr[j] = t;
    }
    return arr;
  }

  /* Session builder: due cards first, then new forms; forms still inside
     their interval are NOT asked (Tano's trick). Only when due+new is
     completely empty (everything proven) does it fall back to the
     not-yet-due cards, so practice never dead-ends. */
  function selectQuestions(pool, cards, count, nowMs, rng) {
    var due = [], fresh = [], later = [];
    pool.forEach(function (slot) {
      slot.forms.forEach(function (form, person) {
        var q = { inf: slot.inf, tense: slot.tense, person: person, answer: form };
        var card = cards[cardKey(q)];
        if (!card) fresh.push(q);
        else if (isDue(card, nowMs)) due.push(q);
        else later.push(q);
      });
    });
    shuffle(due, rng); shuffle(fresh, rng); shuffle(later, rng);
    var out = due.concat(fresh);
    if (!out.length) out = later;
    return out.slice(0, count);
  }

  /* Mastery, computed only from stored cards: per tense, % of attempted
     cards that sit in box 4-5. */
  function masteryFromCards(cards) {
    var byTense = {};
    Object.keys(cards).forEach(function (key) {
      var parts = key.split("|");
      if (parts.length !== 4) return;
      var tk = parts[1] + "|" + parts[2], c = cards[key];
      if (!byTense[tk]) byTense[tk] = { attempted: 0, mastered: 0, pct: 0 };
      byTense[tk].attempted++;
      if (c && c.b >= 4) byTense[tk].mastered++;
    });
    Object.keys(byTense).forEach(function (tk) {
      var t = byTense[tk];
      t.pct = t.attempted ? Math.round(100 * t.mastered / t.attempted) : 0;
    });
    return byTense;
  }

  /* ================= exam-style timed sets =================
     Pure state machine: examAnswer records an answer and returns ONLY
     progress ({done, left}) — no verdict exists anywhere until examGrade
     is called after the set is finished. */
  var EXAM_COUNT = 20;
  var EXAM_SECONDS = 30;

  function createExam(questions) { return { qs: questions.slice(), given: [] }; }
  function examAnswer(exam, input) {
    if (exam.given.length >= exam.qs.length) return { done: true, left: 0 };
    exam.given.push(input == null ? "" : String(input));
    var left = exam.qs.length - exam.given.length;
    return { done: left === 0, left: left };
  }
  function examGrade(exam) {
    return exam.qs.map(function (q, i) {
      var g = exam.given[i];
      return { inf: q.inf, tense: q.tense, person: q.person, answer: q.answer,
               given: g == null ? "" : g,
               result: g == null ? "wrong" : checkAnswer(g, q.answer) };
    });
  }

  /* ---- stats: {answered, correct, streak, best, sessions, dayStreak,
         lastDay} in localStorage ---- */
  function emptyStats() {
    return { answered: 0, correct: 0, streak: 0, best: 0,
             sessions: 0, dayStreak: 0, lastDay: "" };
  }
  function applyResult(stats, ok) {
    var s = {};
    for (var k in emptyStats()) s[k] = stats[k] || 0;
    s.lastDay = stats.lastDay || "";
    s.answered = stats.answered + 1;
    s.correct = stats.correct + (ok ? 1 : 0);
    s.streak = ok ? stats.streak + 1 : 0;
    s.best = Math.max(stats.best || 0, s.streak);
    return s;
  }
  function dayStr(ms) {
    var d = new Date(ms);
    function p(n) { return (n < 10 ? "0" : "") + n; }
    return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate());
  }
  /* One call per started session: bumps the session count and the
     consecutive-day streak (today / yesterday arithmetic, local time). */
  function noteSession(stats, nowMs) {
    var s = applyResultShape(stats);
    var today = dayStr(nowMs);
    s.sessions = (stats.sessions || 0) + 1;
    if (stats.lastDay === today) { s.dayStreak = stats.dayStreak || 0; return s; }
    s.dayStreak = stats.lastDay === dayStr(nowMs - DAY_MS) ? (stats.dayStreak || 0) + 1 : 1;
    s.lastDay = today;
    return s;
  }
  function applyResultShape(stats) {
    var s = emptyStats();
    for (var k in s) if (stats[k] != null) s[k] = stats[k];
    return s;
  }
  function statsKey(lang) { return "vc-quiz-" + lang; }
  function loadStats(storage, lang) {
    try {
      var raw = storage.getItem(statsKey(lang));
      if (!raw) return emptyStats();
      var s = JSON.parse(raw);
      return { answered: +s.answered || 0, correct: +s.correct || 0,
               streak: +s.streak || 0, best: +s.best || 0,
               sessions: +s.sessions || 0, dayStreak: +s.dayStreak || 0,
               lastDay: typeof s.lastDay === "string" ? s.lastDay : "" };
    } catch (err) { return emptyStats(); }
  }
  function saveStats(storage, lang, stats) {
    try { storage.setItem(statsKey(lang), JSON.stringify(stats)); } catch (err) { /* private mode */ }
  }

  var api = { QUIZ_TENSES: QUIZ_TENSES, normalizeAnswer: normalizeAnswer,
              checkAnswer: checkAnswer, buildPool: buildPool,
              makeQuestion: makeQuestion, emptyStats: emptyStats,
              applyResult: applyResult, loadStats: loadStats, saveStats: saveStats,
              BOX_INTERVAL_DAYS: BOX_INTERVAL_DAYS, DAY_MS: DAY_MS,
              cardKey: cardKey, applyCard: applyCard, isDue: isDue,
              loadCards: loadCards, saveCards: saveCards,
              selectQuestions: selectQuestions, masteryFromCards: masteryFromCards,
              EXAM_COUNT: EXAM_COUNT, EXAM_SECONDS: EXAM_SECONDS,
              createExam: createExam, examAnswer: examAnswer, examGrade: examGrade,
              dayStr: dayStr, noteSession: noteSession };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof window !== "undefined") window.VCQuizCore = api;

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
    var cards = loadCards(window.localStorage, lang);
    var session = { answered: 0, correct: 0 };
    var data = null, pool = [], current = null, answered = false;
    var mode = "practice", queue = [], exam = null, timerId = null, deadline = 0;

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
    function recordAnswer(q, ok) {
      cards = applyCard(cards, cardKey(q), ok, Date.now());
      saveCards(window.localStorage, lang, cards);
      stats = applyResult(stats, ok);
      saveStats(window.localStorage, lang, stats);
      session.answered++; if (ok) session.correct++;
    }
    function showQuestion(q) {
      current = q; answered = false;
      $("[data-quiz-verb]").textContent = q.inf;
      $("[data-quiz-meta]").textContent =
        (cfg.tenseLabels[q.tense] || q.tense) + " · " + cfg.persons[q.person];
      var input = $("[data-quiz-input]");
      input.value = ""; input.disabled = false;
      $("[data-quiz-feedback]").textContent = "";
      $("[data-quiz-feedback]").className = "quiz-feedback";
      $("[data-quiz-speak]").hidden = true;
      input.focus();
    }
    /* ----- practice mode: due cards first, then new ----- */
    function next() {
      stopTimer();
      $("[data-quiz-exam-meta]").hidden = true;
      if (!queue.length) queue = selectQuestions(pool, cards, 60, Date.now(), Math.random);
      var q = queue.shift();
      if (!q) return;
      showQuestion(q);
      $("[data-quiz-check]").hidden = false;
      $("[data-quiz-next]").hidden = true;
    }
    function check() {
      if (!current || answered) return;
      answered = true;
      var res = checkAnswer($("[data-quiz-input]").value, current.answer);
      var ok = res === "correct";
      recordAnswer(current, ok);
      var fb = $("[data-quiz-feedback]");
      if (res === "correct") { fb.textContent = S.correct; fb.className = "quiz-feedback ok"; }
      else if (res === "accent") { fb.textContent = fill(S.accent, { a: current.answer }); fb.className = "quiz-feedback bad"; }
      else { fb.textContent = fill(S.wrong, { a: current.answer }); fb.className = "quiz-feedback bad"; }
      var spk = $("[data-quiz-speak]");
      spk.setAttribute("data-speak", current.answer);
      spk.setAttribute("data-lang", lang);
      spk.hidden = false;
      $("[data-quiz-input]").disabled = true;
      $("[data-quiz-check]").hidden = true;
      $("[data-quiz-next]").hidden = false;
      $("[data-quiz-next]").focus();
      renderStats();
    }
    /* ----- exam mode: 20 timed questions, verdicts only at the end ----- */
    function stopTimer() {
      if (timerId) { clearInterval(timerId); timerId = null; }
    }
    function startTimer() {
      stopTimer();
      deadline = Date.now() + EXAM_SECONDS * 1000;
      var tEl = $("[data-quiz-timer]");
      function tick() {
        var left = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
        tEl.textContent = fill(S.timeLeft, { s: left });
        if (left <= 0) { stopTimer(); submitExamAnswer(); }
      }
      tick();
      timerId = setInterval(tick, 200);
    }
    function examNext() {
      var q = exam.qs[exam.given.length];
      if (!q) return finishExam();
      showQuestion(q);
      $("[data-quiz-check]").hidden = true;
      $("[data-quiz-next]").hidden = true;
      $("[data-quiz-exam-submit]").hidden = false;
      $("[data-quiz-exam-meta]").hidden = false;
      $("[data-quiz-progress]").textContent =
        fill(S.progress, { i: exam.given.length + 1, n: exam.qs.length });
      startTimer();
    }
    function submitExamAnswer() {
      if (!exam || answered) return;
      answered = true; /* locks the timer/input for this question */
      stopTimer();
      examAnswer(exam, $("[data-quiz-input]").value);
      $("[data-quiz-input]").disabled = true;
      if (exam.given.length >= exam.qs.length) finishExam(); else examNext();
    }
    function finishExam() {
      stopTimer();
      $("[data-quiz-exam-meta]").hidden = true;
      $("[data-quiz-exam-submit]").hidden = true;
      var graded = examGrade(exam), nCorrect = 0, items = "";
      graded.forEach(function (g) {
        var ok = g.result === "correct";
        if (ok) nCorrect++;
        recordAnswer(g, ok);
        var line = g.result === "correct" ? S.correct
          : (g.result === "accent" ? fill(S.accent, { a: g.answer }) : fill(S.wrong, { a: g.answer }));
        items += '<li><strong>' + esc(g.inf) + "</strong> · " +
          esc(cfg.tenseLabels[g.tense] || g.tense) + " · " + esc(cfg.persons[g.person]) + "<br>" +
          esc(fill(S.yours, { g: g.given || S.noAnswer })) + "<br>" +
          '<span class="' + (ok ? "exam-ok" : "exam-bad") + '">' + esc(line) + "</span> " +
          '<button class="speak-btn" type="button" data-speak="' + esc(g.answer) +
          '" data-lang="' + lang + '"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.6 5.4a9 9 0 0 1 0 13.2"/></svg>' + esc(S.speak) + "</button></li>";
      });
      var rev = $("[data-quiz-review]");
      rev.innerHTML = "<h3>" + esc(fill(S.examDone, { c: nCorrect, n: graded.length })) + "</h3><ol>" + items + "</ol>";
      rev.hidden = false;
      current = null;
      renderStats();
    }
    function start() {
      var tenses = selectedTenses();
      var fb = $("[data-quiz-feedback]");
      if (!tenses.length) { fb.textContent = S.empty; fb.className = "quiz-feedback bad"; return; }
      var verbMode = box.querySelector("[name='quiz-mode']:checked");
      var sessMode = box.querySelector("[name='quiz-session']:checked");
      mode = sessMode && sessMode.value === "exam" ? "exam" : "practice";
      ensure().then(function (verbs) {
        pool = buildPool(verbs, { tenses: tenses, regularOnly: !!(verbMode && verbMode.value === "regular"),
                                  verb: seed || null });
        if (seed && !pool.length) { pool = buildPool(verbs, { tenses: tenses, regularOnly: false, verb: null }); seed = null; }
        stats = noteSession(stats, Date.now());
        saveStats(window.localStorage, lang, stats);
        $("[data-quiz-play]").hidden = false;
        $("[data-quiz-review]").hidden = true;
        queue = [];
        renderStats();
        if (mode === "exam") {
          var qs = selectQuestions(pool, cards, EXAM_COUNT, Date.now(), Math.random);
          while (qs.length < EXAM_COUNT && pool.length) {
            var extra = makeQuestion(pool, Math.random);
            if (!extra) break;
            if (qs.length && cardKey(extra) === cardKey(qs[qs.length - 1])) continue;
            qs.push(extra);
          }
          exam = createExam(qs);
          if (!qs.length) { fb.textContent = S.empty; fb.className = "quiz-feedback bad"; return; }
          examNext();
        } else {
          exam = null;
          $("[data-quiz-exam-submit]").hidden = true;
          next();
        }
      });
    }
    $("[data-quiz-start]").addEventListener("click", start);
    $("[data-quiz-check]").addEventListener("click", check);
    $("[data-quiz-next]").addEventListener("click", next);
    $("[data-quiz-exam-submit]").addEventListener("click", submitExamAnswer);
    $("[data-quiz-input]").addEventListener("keydown", function (ev) {
      if (ev.key === "Enter") {
        ev.preventDefault();
        if (mode === "exam") submitExamAnswer();
        else if (answered) next(); else check();
      }
    });
    renderStats();
  });
})();
