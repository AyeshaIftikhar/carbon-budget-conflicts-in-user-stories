"""Replay the recorded pilot and score both conditions against the reference."""
import json
from fractions import Fraction
from pathlib import Path

from checker import check

ROOT = Path(__file__).resolve().parent
CLASSES = ("conditional_conflict", "always_conflict", "no_conflict", "insufficient_information")
TOLERANCE = Fraction(1, 100)
AMBIGUOUS = "A09"


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def keyed(rows, ids):
    by_id = {row["id"]: row for row in rows}
    if len(by_id) != len(rows) or by_id.keys() != ids:
        raise ValueError("Expected exactly one prediction per case")
    return by_id


def matches(reference, prediction):
    if reference is None:
        return prediction is None
    return prediction is not None and abs(Fraction(str(reference)) -
                                          Fraction(str(prediction))) <= TOLERANCE


def score(reference, predictions):
    cases = []
    confusion = {label: dict.fromkeys(CLASSES, 0) for label in CLASSES}
    for ref in reference:
        pred = predictions[ref["id"]]
        confusion[ref["verdict"]][pred["verdict"]] += 1
        cases.append(dict(id=ref["id"], expected=ref["verdict"], predicted=pred["verdict"],
                          verdict_ok=ref["verdict"] == pred["verdict"],
                          threshold_expected=ref["threshold"],
                          threshold_predicted=pred["threshold"],
                          threshold_ok=matches(ref["threshold"], pred["threshold"]),
                          evidence_ok=(set(ref["evidence"]) == set(pred["evidence"] or [])
                                       if ref["evidence"] is not None
                                       else pred["evidence"] is None)))
    f1 = []
    for label in CLASSES:
        actual = sum(confusion[label].values())
        predicted = sum(row[label] for row in confusion.values())
        # A class absent from both reference and prediction contributes no error.
        f1.append(2 * confusion[label][label] / (actual + predicted)
                  if actual + predicted else 1.0)
    numeric = [row for row in cases if row["threshold_expected"] is not None]
    return dict(n=len(cases), verdict_correct=sum(row["verdict_ok"] for row in cases),
                macro_f1=sum(f1) / len(f1), numeric_cases=len(numeric),
                threshold_correct=sum(row["threshold_ok"] for row in numeric),
                evidence_correct=sum(row["evidence_ok"] for row in numeric),
                joint_correct=sum(row["verdict_ok"] and row["threshold_ok"] and row["evidence_ok"]
                                  for row in cases), confusion=confusion, cases=cases)


def main():
    cases = read("data/cases.json")
    reference = read("data/reference.json")
    ids = {row["id"] for row in cases}
    keyed(reference, ids)
    baseline = keyed(read("runs/direct.json"), ids)
    extracted = keyed(read("runs/extracted.json"), ids)
    structured = {key: dict(id=key, **check(row["facts"])) for key, row in extracted.items()}
    primary = [row for row in reference if row["id"] != AMBIGUOUS]
    alternative = [dict(row, verdict="conditional_conflict", threshold="1000/3",
                        evidence=list("WECG")) if row["id"] == AMBIGUOUS else row
                   for row in reference]
    comparisons = {name: {arm: score(labels, predictions)
                          for arm, predictions in (("direct", baseline), ("hybrid", structured))}
                   for name, labels in (("primary", primary), ("all_original", reference),
                                        ("all_fixed_week_intensity", alternative))}
    stress_cases = {row["id"]: row["clauses"] for row in read("data/stress_cases.json")}
    stress_ids = set(stress_cases)
    stress_ref = read("data/stress_reference.json")
    keyed(stress_ref, stress_ids)
    stress_raw = keyed(read("runs/stress_extracted.json"), stress_ids)
    stress_structured = {}
    for key, row in stress_raw.items():
        facts = row["facts"]
        sources = [fact.get("source") for fact in facts]
        if any(source not in stress_cases[key] for source in sources):
            raise ValueError(f"{key} extracted a clause ID outside its input")
        stress_structured[key] = dict(id=key, **check(facts))
    stress_direct = keyed(read("runs/stress_direct.json"), stress_ids)
    stress_primary = [row for row in stress_ref if row["id"] != "B09"]
    stress_alternative = [dict(row, verdict="no_conflict") if row["id"] == "B09" else row
                          for row in stress_ref]
    for name, labels in (("stress_primary", stress_primary), ("stress_all", stress_ref),
                         ("stress_peak_as_power_ceiling", stress_alternative)):
        comparisons[name] = {arm: score(labels, predictions)
                             for arm, predictions in (("direct", stress_direct),
                                                      ("hybrid", stress_structured))}
    for filename, payload in (("derived.json", list(structured.values())),
                              ("stress_derived.json", list(stress_structured.values())),
                              ("metrics.json", comparisons)):
        (ROOT / "runs" / filename).write_text(json.dumps(payload, default=str, indent=2) + "\n",
                                                 encoding="utf-8")
    for analysis, arms in comparisons.items():
        for arm, metrics in arms.items():
            summary = {k: v for k, v in metrics.items() if k not in {"cases", "confusion"}}
            print(analysis, arm, summary)
            print("Mismatches:", [row["id"] for row in metrics["cases"]
                                  if not all(row[k] for k in ("verdict_ok", "threshold_ok",
                                                              "evidence_ok"))])


if __name__ == "__main__":
    main()
