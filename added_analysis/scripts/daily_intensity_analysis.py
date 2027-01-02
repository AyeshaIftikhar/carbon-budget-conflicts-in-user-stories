"""Daily load-weighted grid intensity under three stylised electricity schedules.
Usage: python3 daily_intensity_analysis.py <repository folder>
even     = same electricity in all 48 half-hours of the UTC day
cleanest = same electricity in the 24 lowest-intensity half-hours (chosen with hindsight)
dirtiest = same electricity in the 24 highest-intensity half-hours
A day conflicts when load-weighted intensity is strictly above g* = C/(w*e).
"""
import csv, json, sys
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
repo, here = Path(sys.argv[1]), Path(__file__).parent
rows = json.loads((repo/"data/external/grid_snapshot.json").read_text(encoding="utf-8"))["data"]
refs = json.loads((repo/"data/external/reference.json").read_text(encoding="utf-8"))
days = defaultdict(list)
for r in rows: days[r["from"][:10]].append(r["intensity"]["actual"])
assert all(len(v) == 48 for v in days.values()) and len(days) == 7
half = [x for v in days.values() for x in v]
P = {"cleanest": {d: F(sum(sorted(v)[:24]), 24) for d, v in days.items()},
     "even": {d: F(sum(v), 48) for d, v in days.items()},
     "dirtiest": {d: F(sum(sorted(v)[24:]), 24) for d, v in days.items()}}
def save(name, out):
    with open(here/name, "w", newline="") as f:
        w = csv.DictWriter(f, out[0]); w.writeheader(); w.writerows(out)
save("daily_intensity.csv", [dict(day=d, minimum=min(v), **{k: round(float(p[d]), 2) for k, p in P.items()}, maximum=max(v)) for d, v in days.items()])
def verdict(lo, hi, g): return "always" if lo > g else "none" if hi <= g else "conditional"
out = []
for r in refs:
    if r["threshold"] is None: continue
    g = F(str(r["threshold"]))
    out.append(dict(id=r["id"], threshold=float(g), half_hours_above=sum(x > g for x in half),
        **{f"days_{k}": sum(x > g for x in p.values()) for k, p in P.items()},
        verdict_half_hour=verdict(min(half), max(half), g), verdict_daily_mean=verdict(min(P["even"].values()), max(P["even"].values()), g)))
save("threshold_exceedance.csv", out)
for r in out: print(r)
