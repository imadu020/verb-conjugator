/* Verb Conjugator — instant verb search (client-side).
   Accent-insensitive: "etre" finds "être", "oir" finds "oír". */
(function () {
  "use strict";
  function fold(s) {
    return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-search]").forEach(function (box) {
      var lang = box.getAttribute("data-search");
      var input = box.querySelector("input");
      var results = box.querySelector("[data-results]");
      var status = box.querySelector("[data-status]");
      var data = null;
      function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
      function ensure() {
        if (data) return Promise.resolve(data);
        return fetch("/" + lang + "/verbs-index.json")
          .then(function (r) { return r.json(); })
          .then(function (j) { data = j; return j; })
          .catch(function () { data = []; return data; });
      }
      input.addEventListener("focus", ensure);
      input.addEventListener("input", function () {
        var q = fold(input.value.trim());
        if (!q) { results.innerHTML = ""; if (status) status.textContent = ""; return; }
        ensure().then(function (list) {
          var pre = [], sub = [];
          list.forEach(function (v) {
            var f = fold(v.i);
            if (f.indexOf(q) === 0) pre.push(v);
            else if (f.indexOf(q) !== -1) sub.push(v);
          });
          var hits = pre.concat(sub).slice(0, 12);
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
          results.innerHTML = hits.map(function (v) {
            return '<a href="' + v.u + '"><span class="v">' + esc(v.i) + '</span>' +
              '<span class="g">' + esc(v.g || "") + "</span></a>";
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
