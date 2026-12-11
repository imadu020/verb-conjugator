/* Verb Conjugator — instant verb search (client-side).
   Accent-insensitive: "etre" finds "être", "oir" finds "oír".
   Also searches conjugated forms (deconjugation): "fui" finds ir/ser,
   "suis" finds être/suivre, "fiz" finds fazer — the matched form and its
   tense/person are shown so the result explains itself. */
(function () {
  "use strict";
  function fold(s) {
    return String(s).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
  /* Pure matcher, exported for tests. list = verbs-index entries
     {i, g, u, f:[[form, tenseKey, personIdx], ...]}. Returns up to
     `limit` hits: infinitive matches first, then exact form matches,
     then form-prefix matches. Each hit: {v, form, key, person}. */
  function searchVerbs(list, query, limit) {
    var q = fold(String(query || "").trim());
    if (!q) return [];
    limit = limit || 12;
    var infPre = [], infSub = [], formExact = [], formPre = [];
    (list || []).forEach(function (v) {
      var fi = fold(v.i);
      if (fi.indexOf(q) === 0) infPre.push({ v: v });
      else if (fi.indexOf(q) !== -1) infSub.push({ v: v });
      (v.f || []).forEach(function (entry) {
        var ff = fold(entry[0]);
        if (ff === q && fi !== q) {
          formExact.push({ v: v, form: entry[0], key: entry[1], person: entry[2] });
        } else if (q.length >= 3 && ff.indexOf(q) === 0 && ff !== q) {
          formPre.push({ v: v, form: entry[0], key: entry[1], person: entry[2] });
        }
      });
    });
    /* One row per verb+form: a form repeated across tenses (era =
       imperfecto 1sg and 3sg) shows once, with its first tense. */
    function dedupe(hits) {
      var seen = {}, out = [];
      hits.forEach(function (h) {
        var k = h.v.i + "|" + (h.form || "");
        if (!seen[k]) { seen[k] = 1; out.push(h); }
      });
      return out;
    }
    return dedupe(infPre.concat(formExact, infSub, formPre)).slice(0, limit);
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { fold: fold, searchVerbs: searchVerbs };
  }
  if (typeof document === "undefined") return;
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-search]").forEach(function (box) {
      var lang = box.getAttribute("data-search");
      var input = box.querySelector("input");
      var results = box.querySelector("[data-results]");
      var status = box.querySelector("[data-status]");
      var data = null;
      function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
      function ensure() {
        if (data) return Promise.resolve(data);
        return fetch("/" + lang + "/verbs-index.json")
          .then(function (r) { return r.json(); })
          .then(function (j) {
            /* expand compact tense-key indices back to key strings */
            (j.verbs || []).forEach(function (v) {
              v.f = (v.f || []).map(function (e) { return [e[0], j.keys[e[1]], e[2]]; });
            });
            data = j.verbs || [];
            return data;
          })
          .catch(function () { data = []; return data; });
      }
      function formNote(hit) {
        if (!hit.form) return esc(hit.v.g || "");
        var vc = (typeof window !== "undefined" && window.VC) || {};
        var label = (vc.tenseLabels && vc.tenseLabels[hit.key]) || hit.key;
        var mood = hit.key.split("|")[0];
        var persons = (mood === "imperativo" || mood === "imperatif")
          ? (vc.impPersons || []) : (vc.persons || []);
        var person = persons[hit.person] || "";
        return esc(hit.form) + " · " + esc(label) + (person ? " · " + esc(person) : "");
      }
      input.addEventListener("focus", ensure);
      input.addEventListener("input", function () {
        var q = input.value.trim();
        if (!q) { results.innerHTML = ""; if (status) status.textContent = ""; return; }
        ensure().then(function (list) {
          var hits = searchVerbs(list, q, 12);
          if (!hits.length) {
            results.innerHTML = "";
            if (status) {
              status.innerHTML = box.getAttribute("data-nomatch") || "";
              var link = status.querySelector("[data-reg-link]");
              if (link) {
                link.addEventListener("click", function () {
                  var reg = document.querySelector("[data-reg-input]");
                  if (reg) { reg.value = input.value.trim().toLowerCase(); }
                });
              }
            }
            return;
          }
          if (status) status.textContent = "";
          results.innerHTML = hits.map(function (hit) {
            return '<a href="' + hit.v.u + '"><span class="v">' + esc(hit.v.i) + '</span>' +
              '<span class="g">' + formNote(hit) + "</span></a>";
          }).join("");
        });
      });
      input.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
          var first = results.querySelector("a");
          if (first) { e.preventDefault(); location.href = first.getAttribute("href"); }
        }
      });
    });
  });
})();
