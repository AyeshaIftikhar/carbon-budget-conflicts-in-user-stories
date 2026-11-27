"""Fetch the fixed source snapshots used for this extension."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
SOURCES = {
    "neurohub": "https://zenodo.org/records/13880060/files/g18-neurohub.txt?download=1",
    "neso": "https://api.carbonintensity.org.uk/intensity/2026-10-01T00:00Z/2026-10-08T00:00Z",
}
def fetch():
    records = {}
    for name, url in SOURCES.items():
        with urlopen(url, timeout=45) as response:
            payload = response.read()
        path = ROOT / "provenance" / (name + (".txt" if name == "neurohub" else ".json"))
        path.write_bytes(payload)
        records[name] = dict(url=url, retrieved_utc=datetime.now(timezone.utc).isoformat(),
                             sha256=hashlib.sha256(payload).hexdigest(), bytes=len(payload),
                             local_file=str(path.relative_to(ROOT)))
    rows = json.loads((ROOT / "provenance/neso.json").read_text())["data"]
    selected = [r for r in rows if r["from"] >= "2026-10-01T00:00Z"
                and r["to"] <= "2026-10-08T00:00Z"]
    if len(selected) != 336 or any(r["intensity"]["actual"] is None for r in selected):
        raise ValueError("Expected 336 complete half-hour actual readings")
    values = [r["intensity"]["actual"] for r in selected]
    summary = dict(start="2026-10-01T00:00Z", end="2026-10-08T00:00Z",
                   intervals=len(selected), field="actual", unit="gCO2/kWh",
                   minimum=min(values), maximum=max(values),
                   arithmetic_mean=sum(values)/len(values),
                   role="Observed candidate grid conditions, not measured workload emissions.")
    (ROOT / "data/external/grid_snapshot.json").write_text(
        json.dumps(dict(summary=summary,data=selected),indent=2)+"\n")
    records["neurohub"]["distribution"] = "Original text excluded from archive; retrieve using source URL or fetch_sources.py. Paraphrases and line hashes included."
    records["neso"]["licence"] = "CC BY 4.0"
    records["neso"]["attribution"] = "National Energy System Operator, Carbon Intensity API, Great Britain"
    (ROOT / "provenance/source_manifest.json").write_text(json.dumps(records,indent=2)+"\n")
    print(summary)
    stories=(ROOT/"provenance/neurohub.txt").read_text().splitlines()
    for i in [8,10,15,50,51,62,72,78,81,92]:
        print(i+1, stories[i])
if __name__=="__main__":
    fetch()
