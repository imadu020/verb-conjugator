/* Wave A (Beyond Winners) — Leitner spaced repetition, mastery map math,
   exam-style timed sets, session streaks, voice picking.
   Run: node tests/leitner.test.mjs */
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const Q = require(join(ROOT, "assets/js/quiz.js"));
const SPK = require(join(ROOT, "assets/js/speak.js"));

let bad = 0;
const fail = (...a) => { bad++; console.log("FAIL", ...a); };
const DAY = Q.DAY_MS;
const T0 = Date.UTC(2026, 0, 5, 12, 0, 0); // a fixed simulated "now"

/* deterministic RNG */
function mulberry32(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* ---------- Leitner transitions on seeded answers ---------- */
const K = "hablar|indicativo|presente|0";
let cards = {};
cards = Q.applyCard(cards, K, false, T0);
if (cards[K].b !== 1) fail("wrong answer must send card to box 1:", JSON.stringify(cards[K]));
if (cards[K].due !== T0) fail("box 1 must be due immediately (next session):", cards[K].due);
cards = Q.applyCard(cards, K, true, T0);
if (cards[K].b !== 2) fail("right answer must advance box 1 -> 2:", JSON.stringify(cards[K]));
if (cards[K].due !== T0 + 2 * DAY) fail("box 2 interval must be +2 days:", cards[K].due);
cards = Q.applyCard(cards, K, true, T0 + 2 * DAY);
if (cards[K].b !== 3 || cards[K].due !== T0 + 2 * DAY + 5 * DAY) fail("box 3 interval must be +5 days:", JSON.stringify(cards[K]));
cards = Q.applyCard(cards, K, true, T0 + 7 * DAY);
if (cards[K].b !== 4 || cards[K].due !== T0 + 7 * DAY + 12 * DAY) fail("box 4 interval must be +12 days:", JSON.stringify(cards[K]));
cards = Q.applyCard(cards, K, true, T0 + 19 * DAY);
if (cards[K].b !== 5 || cards[K].due !== null) fail("box 5 must be mastered/retired (due null):", JSON.stringify(cards[K]));
cards = Q.applyCard(cards, K, true, T0 + 40 * DAY);
if (cards[K].b !== 5) fail("box 5 must stay box 5:", JSON.stringify(cards[K]));
cards = Q.applyCard(cards, K, false, T0 + 41 * DAY);
if (cards[K].b !== 1 || cards[K].due !== T0 + 41 * DAY) fail("wrong from box 5 must drop to box 1:", JSON.stringify(cards[K]));
if (cards[K].n !== 7) fail("attempt counter must count every answer:", cards[K].n);
/* a brand-new card answered right first time advances exactly one box */
const fresh = Q.applyCard({}, "ser|indicativo|presente|0", true, T0);
if (fresh["ser|indicativo|presente|0"].b !== 2) fail("new card + right must land in box 2:", JSON.stringify(fresh));
/* applyCard must not mutate its input */
const before = { [K]: { b: 2, due: T0, n: 1, last: T0 } };
Q.applyCard(before, K, true, T0);
if (before[K].b !== 2) fail("applyCard mutated its input");

/* ---------- due-card selection respects intervals on simulated dates ---------- */
const pool = [
  { inf: "hablar", tense: "indicativo|presente", forms: ["hablo", "hablas", "habla", "hablamos", "habláis", "hablan"] },
  { inf: "comer", tense: "indicativo|presente", forms: ["como", "comes", "come", "comemos", "coméis", "comen"] },
];
const keyOf = (inf, p) => `${inf}|indicativo|presente|${p}`;
const seeded = {};
seeded[keyOf("hablar", 0)] = { b: 2, due: T0 - DAY, n: 1, last: T0 - 3 * DAY };     // due yesterday -> DUE
seeded[keyOf("hablar", 1)] = { b: 3, due: T0 + 4 * DAY, n: 2, last: T0 };          // due in 4 days -> NOT asked
seeded[keyOf("hablar", 2)] = { b: 5, due: null, n: 5, last: T0 - 30 * DAY };       // mastered -> NOT asked
seeded[keyOf("comer", 0)] = { b: 1, due: T0 - 1000, n: 3, last: T0 - 1000 };       // box 1, due -> DUE
const sel = Q.selectQuestions(pool, seeded, 60, T0, mulberry32(7));
const selKeys = sel.map((q) => keyOf(q.inf, q.person));
if (sel.length !== 10) fail("selection must be due(2) + new(8) = 10, got", sel.length, selKeys.join(","));
if (selKeys.includes(keyOf("hablar", 1))) fail("card inside its interval was asked:", selKeys.join(","));
if (selKeys.includes(keyOf("hablar", 2))) fail("mastered (box 5) card was asked:", selKeys.join(","));
const firstTwo = selKeys.slice(0, 2).sort();
if (firstTwo.join(",") !== [keyOf("comer", 0), keyOf("hablar", 0)].sort().join(","))
  fail("due cards must come before new ones:", selKeys.join(","));
/* every selected answer is the pool's verbatim form */
for (const q of sel) {
  const slot = pool.find((s) => s.inf === q.inf);
  if (slot.forms[q.person] !== q.answer) fail("selected answer drifted from pool:", q.inf, q.person);
}
/* 3 days later the box-3 card's interval has expired -> it becomes due and leads */
const sel2 = Q.selectQuestions(pool, seeded, 60, T0 + 5 * DAY, mulberry32(7));
if (!sel2.map((q) => keyOf(q.inf, q.person)).includes(keyOf("hablar", 1)))
  fail("card whose interval expired must be asked again");
/* everything mastered -> fallback still returns questions (never dead-ends) */
const allMastered = {};
for (const s of pool) s.forms.forEach((_, p) => { allMastered[keyOf(s.inf, p)] = { b: 5, due: null, n: 9, last: T0 }; });
if (!Q.selectQuestions(pool, allMastered, 5, T0, mulberry32(3)).length) fail("all-mastered fallback returned nothing");
/* isDue edges */
if (Q.isDue(null, T0)) fail("missing card is new, not due");
if (Q.isDue({ b: 5, due: null }, T0 + 999 * DAY)) fail("box 5 is never due");
if (!Q.isDue({ b: 1, due: T0 }, T0)) fail("box 1 due at its timestamp");

/* ---------- mastery % from a seeded history ---------- */
const hist = {};
hist["hablar|indicativo|presente|0"] = { b: 5, due: null, n: 6, last: T0 };
hist["hablar|indicativo|presente|1"] = { b: 4, due: T0 + 12 * DAY, n: 4, last: T0 };
hist["hablar|indicativo|presente|2"] = { b: 2, due: T0 + 2 * DAY, n: 2, last: T0 };
hist["hablar|indicativo|presente|3"] = { b: 1, due: T0, n: 3, last: T0 };
hist["hablar|indicativo|preterito|0"] = { b: 4, due: T0 + 12 * DAY, n: 4, last: T0 };
hist["hablar|indicativo|preterito|1"] = { b: 5, due: null, n: 7, last: T0 };
const m = Q.masteryFromCards(hist);
if (!m["indicativo|presente"] || m["indicativo|presente"].attempted !== 4 || m["indicativo|presente"].mastered !== 2 || m["indicativo|presente"].pct !== 50)
  fail("presente mastery must be 2/4 = 50%:", JSON.stringify(m["indicativo|presente"]));
if (!m["indicativo|preterito"] || m["indicativo|preterito"].pct !== 100)
  fail("preterito mastery must be 2/2 = 100%:", JSON.stringify(m["indicativo|preterito"]));
if (Object.keys(Q.masteryFromCards({})).length !== 0) fail("empty history must give empty mastery");

/* ---------- cards persistence round-trip, per language ---------- */
const store = new Map();
const storage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)) };
Q.saveCards(storage, "pt", hist);
if (JSON.stringify(Q.loadCards(storage, "pt")) !== JSON.stringify(hist)) fail("cards round-trip failed");
if (Object.keys(Q.loadCards(storage, "es")).length !== 0) fail("cards leaked across languages");

/* ---------- exam-style set: no verdict until submission ---------- */
if (Q.EXAM_COUNT !== 20) fail("exam set must be 20 questions");
if (!(Q.EXAM_SECONDS > 0)) fail("exam needs a per-question timer");
const examQs = [];
for (let i = 0; i < Q.EXAM_COUNT; i++)
  examQs.push({ inf: "hablar", tense: "indicativo|presente", person: i % 6, answer: "forma" + i });
const exam = Q.createExam(examQs);
for (let i = 0; i < Q.EXAM_COUNT; i++) {
  const r = Q.examAnswer(exam, i % 2 ? "forma" + i : "mal");
  if ("result" in r || "correct" in r || "answer" in r || "ok" in r)
    fail("examAnswer leaked a verdict before submission:", JSON.stringify(r));
  if (i < Q.EXAM_COUNT - 1 && r.done) fail("exam finished early at", i);
  if (i === Q.EXAM_COUNT - 1 && !r.done) fail("exam not done after 20 answers");
}
const graded = Q.examGrade(exam);
if (graded.length !== 20) fail("grade must cover all 20 questions");
if (graded.filter((g) => g.result === "correct").length !== 10)
  fail("grade must mark exactly the 10 right answers correct:", graded.map((g) => g.result).join(","));
if (graded[1].answer !== "forma1" || graded[1].given !== "forma1") fail("grade rows must carry question + given answer");
/* unanswered (timer-expired) entries grade as wrong, never correct */
const exam2 = Q.createExam(examQs.slice(0, 2));
Q.examAnswer(exam2, "");
const g2 = Q.examGrade(exam2);
if (g2[0].result !== "wrong" || g2[1].result !== "wrong") fail("blank/missing answers must grade wrong");

/* ---------- session counting + day streak ---------- */
let st = Q.emptyStats();
st = Q.noteSession(st, T0);
if (st.sessions !== 1 || st.dayStreak !== 1) fail("first session: sessions 1, streak 1:", JSON.stringify(st));
st = Q.noteSession(st, T0 + 3600000);
if (st.sessions !== 2 || st.dayStreak !== 1) fail("same-day session must not bump the day streak:", JSON.stringify(st));
st = Q.noteSession(st, T0 + DAY);
if (st.dayStreak !== 2) fail("next-day session must extend the streak to 2:", JSON.stringify(st));
st = Q.noteSession(st, T0 + 4 * DAY);
if (st.dayStreak !== 1) fail("a gap day must reset the streak to 1:", JSON.stringify(st));
Q.saveStats(storage, "es", st);
const back = Q.loadStats(storage, "es");
if (back.sessions !== 4 || back.dayStreak !== 1 || back.lastDay !== st.lastDay) fail("stats session fields round-trip:", JSON.stringify(back));

/* ---------- pronunciation: voice picking ---------- */
const voices = [{ lang: "en-US" }, { lang: "fr-CA" }, { lang: "fr-FR" }, { lang: "pt-BR" }];
if (SPK.pickVoice(voices, "fr").lang !== "fr-CA") fail("pickVoice must return the first matching voice");
if (SPK.pickVoice(voices, "es") !== null) fail("pickVoice must be null when no voice matches (utterance still attempted with lang tag)");
if (SPK.pickVoice([], "pt") !== null) fail("pickVoice on empty list must be null");

console.log(`leitner.test: ${bad} failures`);
process.exit(bad ? 1 : 0);
