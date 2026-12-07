/* quiz.js vs the shipped dataset + the built quiz-data.json.
   Every generated question's answer must equal the table cell verbatim.
   Run: node tests/quiz.test.mjs  (after python3 build.py) */
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const Q = require(join(ROOT, "assets/js/quiz.js"));

let bad = 0;
const fail = (...a) => { bad++; console.log("FAIL", ...a); };

/* deterministic RNG so the sample is reproducible */
function mulberry32(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

let sampled = 0;
for (const lang of ["es", "fr", "pt"]) {
  const raw = JSON.parse(readFileSync(join(ROOT, `data/verbs_${lang}.json`), "utf8"));
  const byInf = Object.fromEntries(raw.verbs.map((v) => [v.inf, v]));
  if (raw.verbs.length !== 500) fail(lang, "dataset is not 500 verbs:", raw.verbs.length);

  /* the built quiz-data.json must be a verbatim slice of the dataset */
  const built = JSON.parse(readFileSync(join(ROOT, `${lang}/quiz-data.json`), "utf8"));
  if (built.verbs.length !== 500) fail(lang, "quiz-data is not 500 verbs:", built.verbs.length);
  for (const v of built.verbs) {
    const src = byInf[v.i];
    if (!src) { fail(lang, "quiz-data verb not in dataset:", v.i); continue; }
    if (v.r !== !!src.regular) fail(lang, "regular flag drift:", v.i);
    for (const key of Q.QUIZ_TENSES[lang]) {
      const a = JSON.stringify(v.f[key]), b = JSON.stringify(src.forms[key]);
      if (a !== b) fail(lang, "quiz-data form drift:", v.i, key);
    }
  }

  /* generate questions from the built data; answers must match the tables */
  const pool = Q.buildPool(built.verbs, { tenses: Q.QUIZ_TENSES[lang], regularOnly: false, verb: null });
  if (!pool.length) fail(lang, "empty pool");
  const rng = mulberry32(1234 + lang.length);
  for (let n = 0; n < 60; n++) {
    const q = Q.makeQuestion(pool, rng);
    sampled++;
    const want = byInf[q.inf].forms[q.tense][q.person];
    if (q.answer !== want) fail(lang, "answer mismatch:", q.inf, q.tense, q.person, "quiz:", q.answer, "table:", want);
    if (Q.checkAnswer(q.answer, q.answer) !== "correct") fail(lang, "own answer not correct:", q.inf);
  }

  /* regular-only pool must contain no irregular verb */
  const regPool = Q.buildPool(built.verbs, { tenses: Q.QUIZ_TENSES[lang], regularOnly: true, verb: null });
  if (!regPool.length) fail(lang, "empty regular pool");
  for (const slot of regPool) if (!byInf[slot.inf].regular) fail(lang, "irregular in regular pool:", slot.inf);

  /* seeded-verb pool must contain only that verb */
  const seedInf = raw.verbs[10].inf;
  const seedPool = Q.buildPool(built.verbs, { tenses: Q.QUIZ_TENSES[lang], regularOnly: false, verb: seedInf });
  if (!seedPool.length || seedPool.some((s) => s.inf !== seedInf)) fail(lang, "seed pool wrong:", seedInf);
}

/* answer checking: exact / case+space tolerant / accent-only / wrong */
if (Q.checkAnswer("  HABLO ", "hablo") !== "correct") fail("case/space tolerance");
if (Q.checkAnswer("hablo", "habló") !== "accent") fail("accent-only diff must be 'accent'");
if (Q.checkAnswer("ai parle", "ai parlé") !== "accent") fail("fr accent-only diff");
if (Q.checkAnswer("xyz", "hablo") !== "wrong") fail("wrong answer");
if (Q.checkAnswer("", "hablo") !== "wrong") fail("empty answer");

/* streak persistence through a localStorage-shaped fake */
const store = new Map();
const storage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)) };
let s = Q.loadStats(storage, "es");
s = Q.applyResult(s, true); s = Q.applyResult(s, true); s = Q.applyResult(s, false); s = Q.applyResult(s, true);
if (s.answered !== 4 || s.correct !== 3 || s.streak !== 1 || s.best !== 2) fail("stats math:", JSON.stringify(s));
Q.saveStats(storage, "es", s);
const back = Q.loadStats(storage, "es");
if (JSON.stringify(back) !== JSON.stringify(s)) fail("stats round-trip:", JSON.stringify(back));
if (Q.loadStats(storage, "fr").answered !== 0) fail("stats leaked across languages");

console.log(`quiz.test: ${sampled} generated questions sampled across es/fr/pt, ${bad} failures`);
process.exit(bad ? 1 : 0);
