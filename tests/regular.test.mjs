/* regular.js vs the shipped dataset, for known-regular verbs.
   Run: node tests/regular.test.mjs */
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const { conjugateRegular } = require(join(ROOT, "assets/js/regular.js"));

const CASES = {
  es: ["hablar", "comer", "vivir"],
  fr: ["parler", "finir", "vendre"],
  pt: ["falar", "comer", "partir"],
};
let cells = 0, bad = 0;
for (const [lang, verbs] of Object.entries(CASES)) {
  const data = JSON.parse(readFileSync(join(ROOT, `data/verbs_${lang}.json`), "utf8"));
  const byInf = Object.fromEntries(data.verbs.map((v) => [v.inf, v]));
  for (const inf of verbs) {
    const got = conjugateRegular(lang, inf);
    const want = byInf[inf].forms;
    if (!got) { console.log("NULL", lang, inf); bad++; continue; }
    for (const [key, forms] of Object.entries(got)) {
      const w = want[key];
      if (w === undefined) continue; // dataset may not carry every JS key
      const a = Array.isArray(forms) ? forms : [forms];
      const b = Array.isArray(w) ? w : [w];
      for (let i = 0; i < Math.max(a.length, b.length); i++) {
        cells++;
        if (a[i] !== b[i]) { bad++; console.log("DIFF", lang, inf, key, i, "js:", a[i], "data:", b[i]); }
      }
    }
  }
}
// sanity: an irregular verb must NOT match the regular pattern everywhere
const es = JSON.parse(readFileSync(join(ROOT, "data/verbs_es.json"), "utf8"));
const ser = Object.fromEntries(es.verbs.map((v) => [v.inf, v]))["ser"];
const reg = conjugateRegular("es", "ser");
if (reg["indicativo|presente"][0] === ser.forms["indicativo|presente"][0]) {
  bad++; console.log("SANITY FAIL: ser presente matched regular pattern");
}
console.log(`regular.test: ${cells} cells compared, ${bad} mismatches`);
process.exit(bad ? 1 : 0);
