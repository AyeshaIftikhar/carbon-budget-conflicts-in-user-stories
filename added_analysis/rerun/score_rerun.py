"""Score the repeated story-based runs.
Usage: python3 score_rerun.py <are_replication folder>
Reads responses/direct_run*.json and responses/extract_run*.json (the raw model replies).
Uses the prototype's own checker.py for the structured condition. Writes rerun_results.json
here and changes nothing in runs/, data/ or outputs/.
"""
import json, re, sys
from fractions import Fraction
from pathlib import Path
repo, here = Path(sys.argv[1]).resolve(), Path(__file__).resolve().parent
sys.path.insert(0, str(repo))
from checker import check

def load(p): return json.loads(p.read_text(encoding="utf-8"))
idmap = load(here / "id_map_DO_NOT_SHARE_WITH_MODEL.json")
refs = {r["id"]: r for r in load(repo / "data/external/reference.json")}
clauses = {c["id"]: set(c["clauses"]) for c in load(repo / "data/external/cases.json")}

def reply(path):
    """Accept plain JSON, or JSON inside a ``` block."""
    text = path.read_text(encoding="utf-8-sig").strip()
    block = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    rows = json.loads(block.group(1) if block else text)
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)) or set(ids) != set(idmap):
        raise SystemExit(f"{path.name}: missing {sorted(set(idmap)-set(ids))}, unexpected {sorted(set(ids)-set(idmap))}, or duplicate IDs")
    return {idmap[r["id"]]: r for r in rows}

def score(pred):
    out = dict(verdict=0, threshold=0, clauses=0, joint=0, cases=len(refs), finite_cases=0, mismatches=[])
    for i, ref in refs.items():
        p = pred[i]
        v = p["verdict"] == ref["verdict"]
        if ref["threshold"] is None:
            t = p["threshold"] is None; e = not p["evidence"]
        else:
            out["finite_cases"] += 1
            try: t = abs(Fraction(str(p["threshold"])) - Fraction(str(ref["threshold"]))) <= Fraction(1, 100)
            except ValueError: t = False
            e = sorted(map(str, p["evidence"] or [])) == sorted(ref["evidence"])
            out["threshold"] += t; out["clauses"] += e
        out["verdict"] += v; out["joint"] += v and t and e
        if not (v and t and e):
            out["mismatches"].append(dict(id=i, expected={k: ref[k] for k in ("verdict", "threshold", "evidence")},
                                          got={k: p.get(k) for k in ("verdict", "threshold", "evidence", "reason")}))
    return out

results = {}
for path in sorted((here / "responses").glob("direct_run*.json")):
    results[path.stem] = score(reply(path))
for path in sorted((here / "responses").glob("extract_run*.json")):
    pred = {}
    for i, row in reply(path).items():
        bad = [f.get("source") for f in row["facts"] if f.get("source") not in clauses[i]]
        if bad: print(f"WARNING {path.name} {i}: cites clauses not in the case: {bad}")
        pred[i] = check(row["facts"])
    results[path.stem] = score(pred)
if not results: raise SystemExit("No responses found. Save them as responses/direct_run1.json and responses/extract_run1.json")
(here / "rerun_results.json").write_text(json.dumps(results, indent=2, default=str) + "\n", encoding="utf-8")
for name, r in results.items():
    print(f"{name}: verdicts {r['verdict']}/{r['cases']}, thresholds {r['threshold']}/{r['finite_cases']}, "
          f"clauses {r['clauses']}/{r['finite_cases']}, all correct {r['joint']}/{r['cases']}")
    for m in r["mismatches"]: print("   mismatch:", m["id"], m["got"])
