# Release notes: v1.0.0

First release of the prototype, scenarios, and recorded results for "Detecting Conditional Carbon Budget Conflicts in Agile User Stories by Identifying the Grid Carbon Intensity at Which Requirements Become Infeasible" by Ayesha Iftikhar, Ayan Tufail, and Arfan Arshad.

**Manuscript version:** draft PDF dated 26 December 2026.

## Contents

- The deterministic checker and command-line prototype
- 64 scenarios: 24 initial synthetic, 16 synthetic stress, and 24 source-derived augmented
- Reference labels, stored separately from scenario inputs
- The six prompts and saved LLM responses
- Evaluation scripts, tests, metrics, and provenance records

## Reproduce the results

```sh
python3 run_all.py
```

This needs Python 3.10 or newer and no other packages. On the 62 primary cases, both the direct and hybrid approaches give 62/62 verdicts, 48/48 finite thresholds, 48/48 exact clause sets, and a macro-F1 of 1.00. A09 and B09 are ambiguous, so they are kept but scored separately.

## Limitations

- The hybrid approach was not more accurate than direct LLM reasoning.
- Evaluation replays saved responses. It does not run a model or parse new stories.
- Workloads, energy figures, and carbon caps are synthetic or constructed.
- Labels were not independently checked by human annotators.
- The model version and settings for the recorded runs are unknown.
- Case IDs in the augmented set follow a pattern that matches the verdicts.
- The final saved responses for the augmented set are byte-identical to those from the superseded trial.
- `no_conflict` does not guarantee real-world compliance.
- The model covers operational electricity only, not a complete Software Carbon Intensity assessment.

See [docs/limitations.md](docs/limitations.md) for details.

## Licence

Code is licensed under MIT, and data and documentation under CC BY 4.0. Third-party material keeps its own terms (see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).

## Changes from the original prototype archive

- Scripts read and write UTF-8 explicitly, so exports are correct on systems with other default encodings.
- Scoring handles subsets in which a verdict does not occur.
- Line endings are fixed in Git, so file hashes match after cloning.
- Documentation, citation metadata, licences, and third-party notices were added.

The scenarios, labels, prompts, saved responses, checker logic, and results are unchanged.
