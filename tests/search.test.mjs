/* Form-search (deconjugation) tests against the shipped index files. */
import { readFileSync } from "fs";
import { createRequire } from "module";
const require = createRequire(import.meta.url);
const { searchVerbs, fold } = require("../assets/js/search.js");
let fails = 0;
function load(lang) {
  const j = JSON.parse(readFileSync(new URL(`../${lang}/verbs-index.json`, import.meta.url)));
  j.verbs.forEach(v => { v.f = v.f.map(e => [e[0], j.keys[e[1]], e[2]]); });
  return j.verbs;
}
function expect(lang, query, infinitives) {
  const hits = searchVerbs(load(lang), query, 12);
  const got = hits.map(h => h.v.i);
  for (const want of infinitives) {
    if (!got.includes(want)) { console.log(`FAIL ${lang} "${query}": missing ${want}, got ${got.join(",")}`); fails++; }
  }
  return hits;
}
expect("es", "fui", ["ir", "ser"]);            // preterite of both
expect("es", "tengo", ["tener"]);
expect("es", "hablar", ["hablar"]);            // infinitive still first-class
expect("es", "hablando", ["hablar"]);          // gerund
expect("fr", "suis", ["être", "suivre"]);      // je suis = both verbs
expect("fr", "etre", ["être"]);                // accent-insensitive infinitive
expect("fr", "allés", ["aller"]);              // plural participle in compounds
expect("pt", "fiz", ["fazer"]);
expect("pt", "sou", ["ser"]);
expect("pt", "fazermos", ["fazer"]);           // personal infinitive
const none = searchVerbs(load("es"), "zzzzqq", 12);
if (none.length) { console.log("FAIL nonsense query returned hits"); fails++; }
if (fold("Être") !== "etre") { console.log("FAIL fold"); fails++; }
/* Index completeness, exhaustive: every simple (single-word) form in the
   dataset must be present in that verb's search index, and every indexed
   form must exist in the dataset. (Matcher behaviour is covered above.) */
for (const lang of ["es", "fr", "pt"]) {
  const list = load(lang);
  const data = JSON.parse(readFileSync(new URL(`../data/verbs_${lang}.json`, import.meta.url)));
  const byInf = Object.fromEntries(list.map(v => [v.i, new Set(v.f.map(e => e[0]))]));
  let checked = 0;
  for (const v of data.verbs) {
    const want = new Set();
    for (const forms of Object.values(v.forms)) {
      for (const f of (Array.isArray(forms) ? forms : [forms])) {
        if (f && !f.includes(" ")) want.add(f);
      }
    }
    for (const f of want) {
      if (!byInf[v.inf].has(f)) { console.log(`FAIL ${lang} ${v.inf}: form "${f}" missing from index`); fails++; }
      checked++;
    }
    for (const f of byInf[v.inf]) {
      if (!want.has(f)) { console.log(`FAIL ${lang} ${v.inf}: indexed form "${f}" not in dataset`); fails++; }
    }
  }
  console.log(`${lang}: ${checked} dataset forms verified in index`);
}
console.log(`search.test: ${fails} failures`);
process.exit(fails ? 1 : 0);
