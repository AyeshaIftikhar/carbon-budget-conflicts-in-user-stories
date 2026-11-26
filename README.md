# Conditional carbon budget conflicts in agile user stories

Replication materials for the original research manuscript draft.

## Replay the recorded trial

Python 3.12 was used. No third-party packages, credentials, or network access are required to reproduce the recorded results.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m unittest discover -v
python3 evaluate.py
```

The evaluator reads the four saved model outputs, recomputes the structured predictions, and writes the derived JSON and case-level metrics to `runs/`. The primary analyses are `primary` and `stress_primary`. The remaining analyses include the two cases whose labels depend on interpretation. See `data/reference_notes.md` for the alternative assumptions.

- `data/cases.json` and `data/stress_cases.json` contain the exact model inputs.
- `data/reference.json` and `data/stress_reference.json` contain the reference answers. A rational number is encoded as a string when needed.
- The four prompt Markdown files contain the experimental instructions.
- `runs/direct.json`, `runs/extracted.json`, `runs/stress_direct.json`, and `runs/stress_extracted.json` are the original recorded model outputs. The first two are for the initial set.
- `checker.py` accepts the observations emitted by the extraction prompt and returns the deterministic verdict and a trace where the input permits calculation. A no-conflict verdict is scoped to the encoded model.

## Check another requirements bundle

Use the appropriate extraction prompt with a new bundle and pass the resulting `facts` list to `check(facts)`. The checker expects one scope-compatible fact for each of W (daily successful workload floor), E (electricity floor per successful unit), C (daily operational emissions cap), and G (grid intensity interval). It returns exact Fraction values for derived quantities.

The comparison used one isolated ChatGPT Codex execution per condition per set with the inherited default model configuration. The model snapshot and decoding settings were not exposed. The exact replay uses the saved outputs. Fresh model generations may differ. The reference scenarios and initial annotations were created with AI assistance and independently rechecked by an isolated AI execution. The pilot did not include human annotators or operational measurements.

Before using the study as a journal submission, review the full manuscript and all labels, verify the submission declarations, and arrange a persistent archive if required.
