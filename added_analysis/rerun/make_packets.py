"""Build the two ready-to-paste rerun files for the 24 story-based cases.
Usage: python3 make_packets.py <are_replication folder>
Case wording, scope and context are unchanged. Case IDs are replaced with random codes,
the order is shuffled, and the family, source_record and provenance fields are removed.
The only prompt change is CO2e -> CO2 in the direct prompt, to match the cases.
"""
import json, random, sys
from pathlib import Path
repo, here = Path(sys.argv[1]), Path(__file__).resolve().parent
cases = json.loads((repo / "data/external/cases.json").read_text(encoding="utf-8"))
rng = random.Random(20270102)
rng.shuffle(cases)
codes = rng.sample(range(1000, 10000), len(cases))
idmap = {f"CASE-{n}": c["id"] for n, c in zip(codes, cases)}
neutral = [dict(id=k, scope=c["scope"], context=c["context"], clauses=c["clauses"]) for k, c in zip(idmap, cases)]
direct = (repo / "external_direct_prompt.md").read_text(encoding="utf-8").strip()
if "g CO2e/kWh" in direct:
    direct = direct.replace("g CO2e/kWh", "g CO2/kWh")
extract = (repo / "external_extract_prompt.md").read_text(encoding="utf-8").strip()
body = "\n\nCases:\n" + json.dumps(neutral, indent=1, ensure_ascii=False) + "\n"
(here / "1_paste_direct.txt").write_text(direct + body, encoding="utf-8")
(here / "2_paste_extract.txt").write_text(extract + body, encoding="utf-8")
(here / "id_map_DO_NOT_SHARE_WITH_MODEL.json").write_text(json.dumps(idmap, indent=1) + "\n", encoding="utf-8")
print("Wrote", len(neutral), "cases to each file")
