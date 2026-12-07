#!/usr/bin/env python3
"""One-off data patch (already applied 7 Dec 2026; kept for provenance).

The PT regular paradigm originally missed the written accent in the vós
form of the subjunctive imperfect (falásseis, comêsseis, partísseis), so
extract_data.py flagged that cell as "irregular" in otherwise regular
verbs. paradigms.py and assets/js/regular.js are fixed; this script clears
the false flag in data/verbs_pt.json wherever the shipped form equals the
corrected paradigm form, and recomputes each verb's `regular` field.

Second rule (same story): the -er pluperfect nós/vós endings are
êramos/êreis post-Acordo, not éramos/éreis — the paradigm's old spelling
flagged comer & friends as irregular on those two cells only.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paradigms  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "data", "verbs_pt.json")
data = json.load(open(path, encoding="utf-8"))
fixed = 0
for rec in data["verbs"]:
    key = "subjuntivo|imperfeito"
    flags = rec["irr"].get(key)
    if isinstance(flags, list) and flags[4]:
        reg = paradigms.pt_regular(rec["inf"])
        if rec["forms"][key][4] == reg[("subjuntivo", "imperfeito")][4]:
            flags[4] = False
            fixed += 1
    key2 = "indicativo|mais_que_perfeito"
    flags2 = rec["irr"].get(key2)
    if rec["group"] == "er" and isinstance(flags2, list) and (flags2[3] or flags2[4]):
        reg2 = paradigms.pt_regular(rec["inf"])[("indicativo", "mais_que_perfeito")]
        for i in (3, 4):
            if flags2[i] and rec["forms"][key2][i] == reg2[i]:
                flags2[i] = False
                fixed += 1
    rec["regular"] = not any(
        (any(f) if isinstance(f, list) else f) for f in rec["irr"].values())
json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("cleared false vós flags:", fixed)
print("regular PT verbs now:", sum(1 for r in data["verbs"] if r["regular"]))
