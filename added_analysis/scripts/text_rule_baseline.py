"""No-LLM baseline for the 24 source-derived cases (issues S1, S22).
Usage: python3 text_rule_baseline.py <repository folder>
Written AFTER seeing the case wording: it shows how templated the text is, not that rules generalise.
"""
import csv, json, re, sys
from fractions import Fraction as F
from pathlib import Path

repo = Path(sys.argv[1])
cases = json.loads((repo / "data/external/cases.json").read_text(encoding="utf-8"))
refs = {r["id"]: r for r in json.loads((repo / "data/external/reference.json").read_text(encoding="utf-8"))}
KWH = {"mWh": F(1, 10**6), "Wh": F(1, 1000), "kWh": F(1), "J": F(1, 3600000), "kJ": F(1, 3600)}
num = lambda s: F(s.replace(",", ""))

def solve(clauses):
    w = e = c = lo = hi = None
    for t in clauses.values():
        if m := re.search(r"at least ([\d,.]+) successful", t): w = num(m[1])
        if m := re.search(r"at least ([\d,.]+) (mWh|kWh|Wh|kJ|J)\b(?: per ([\d,]+))?", t):
            e = num(m[1]) * KWH[m[2]] / (num(m[3]) if m[3] else 1)
        if m := re.search(r"no more than ([\d,.]+) (kg|g) CO2", t): c = num(m[1]) * (1000 if m[2] == "kg" else 1)
        if m := re.search(r"span (\d+)\u2013(\d+) g", t): lo, hi = F(m[1]), F(m[2])
    if None in (w, e, c, lo, hi) or not w * e: return "insufficient_information", None
    g = c / (w * e)
    return ("always_conflict" if lo > g else "no_conflict" if hi <= g else "conditional_conflict"), g

BY_DIGIT = dict(zip("0123", ("insufficient_information", "always_conflict", "conditional_conflict", "no_conflict")))
rows = []
for case in cases:
    ref = refs[case["id"]]; verdict, g = solve(case["clauses"]); t = ref["threshold"]
    rows.append(dict(id=case["id"], reference=ref["verdict"], text_rule=verdict,
        reference_threshold=t, text_rule_threshold=None if g is None else float(g),
        verdict_ok=verdict == ref["verdict"],
        threshold_ok=(g is None) == (t is None) and (g is None or abs(g - F(str(t))) <= F(1, 100)),
        id_digit_ok=BY_DIGIT[case["id"][-1]] == ref["verdict"]))
with open(Path(__file__).with_name("text_rule_baseline_results.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, rows[0]); wr.writeheader(); wr.writerows(rows)
fin = [r for r in rows if r["reference_threshold"] is not None]
print("text-rule verdicts", sum(r["verdict_ok"] for r in rows), "/", len(rows))
print("text-rule finite thresholds", sum(r["threshold_ok"] for r in fin), "/", len(fin))
print("ID-digit verdicts", sum(r["id_digit_ok"] for r in rows), "/", len(rows))
