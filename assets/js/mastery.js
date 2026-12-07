/* Verb Conjugator — mastery map page.
   Everything on this page is computed ONLY from the visitor's own stored
   quiz history in this browser (Leitner cards + stats written by quiz.js).
   No history -> an honest empty state, never invented numbers. */
(function () {
  "use strict";
  if (typeof document === "undefined") return;
  document.addEventListener("DOMContentLoaded", function () {
    var box = document.querySelector("[data-mastery]");
    if (!box || typeof window === "undefined" || !window.VCM || !window.VCQuizCore) return;
    var cfg = window.VCM, lang = cfg.lang, S = cfg.strings, core = window.VCQuizCore;
    function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
    function fill(tpl, map) {
      return tpl.replace(/\{(\w)\}/g, function (_, k) { return map[k] != null ? map[k] : _; });
    }
    var cards = core.loadCards(window.localStorage, lang);
    var stats = core.loadStats(window.localStorage, lang);
    var target = box.querySelector("[data-mastery-body]");
    var attemptedTotal = Object.keys(cards).length;
    if (!attemptedTotal && !stats.answered) {
      target.innerHTML = '<p class="quiz-seeded">' + esc(S.empty) + "</p>";
      return;
    }
    var byTense = core.masteryFromCards(cards);
    var rows = "", masteredTotal = 0;
    core.QUIZ_TENSES[lang].forEach(function (tk) {
      var t = byTense[tk] || { attempted: 0, mastered: 0, pct: 0 };
      masteredTotal += t.mastered;
      rows += "<tr><th>" + esc(cfg.tenseLabels[tk] || tk) + "</th>" +
        "<td>" + (t.attempted ? t.pct + "%" : "–") + "</td>" +
        "<td>" + fill(S.cell, { m: t.mastered, n: t.attempted }) + "</td></tr>";
    });
    target.innerHTML =
      '<table class="conj mastery-table"><thead><tr><th>' + esc(S.colTense) + "</th><th>" +
      esc(S.colPct) + "</th><th>" + esc(S.colCards) + "</th></tr></thead><tbody>" + rows + "</tbody></table>" +
      '<p class="quiz-stats">' + esc(fill(S.summary, { m: masteredTotal, n: attemptedTotal })) + " · " +
      esc(fill(S.sessions, { n: stats.sessions })) + " · " +
      esc(fill(S.streak, { s: stats.dayStreak })) + "</p>";
  });
})();
