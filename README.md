# Conditional carbon budget conflicts in agile user stories

Replication materials for the original research manuscript draft.

The study asks whether a set of agile acceptance criteria about operational electricity emissions can all hold at once. Each case (a "bundle") states four things:

| Clause | Meaning |
|---|---|
| **W** | Minimum daily successful workload (e.g. at least 4,000 images per day) |
| **E** | Lower bound on electricity per successful unit (e.g. at least 0.2 Wh per image) |
| **C** | Upper cap on daily operational emissions (e.g. at most 400 g CO2e per day) |
| **G** | Range of grid carbon intensity (e.g. 200–650 g CO2e/kWh) |

The answer is one of four verdicts. The threshold is the cap divided by the minimum daily energy, in g/kWh. A conflict exists strictly above it.

- `always_conflict`: the cap cannot be met anywhere in the grid range.
- `conditional_conflict`: the cap cannot be met in part of the grid range.
- `no_conflict`: the cap can be met throughout the range (under the encoded lower-bound model).
- `insufficient_information`: the clauses do not give a comparable set of constraints, for example because they refer to different deployments or are missing.

## Quick start

Python 3.10 or newer, standard library only. The recorded results used Python 3.12. No packages, API keys, or network access are needed.

```sh
python3 run_all.py
```

On Windows, use `python run_all.py` or `py run_all.py`. This runs the 13 tests, replays all three datasets from the saved model outputs, and writes reports to `outputs/`. Expected output:

```
direct: verdicts 62/62; finite thresholds 48/48; exact evidence 48/48; macro-F1 1.0000
hybrid: verdicts 62/62; finite thresholds 48/48; exact evidence 48/48; macro-F1 1.0000
```

`START_HERE.md` has a step-by-step guide and commands for inspecting single cases.

## What the study compares

Each dataset was given to an AI model in two ways. Each has its own prompt.

1. **Direct**: the model reads the bundle and returns the verdict, threshold, and supporting clause IDs itself.
2. **Hybrid (extract + check)**: the model only extracts the quantities, units, periods, and scopes as structured `facts`. The deterministic `checker.py` then normalizes units, calculates the threshold exactly, and assigns the verdict.

Both conditions are scored against the same reference answers. On the recorded runs, both reach the same score on the 62 primary cases, so this replay does not show a general accuracy advantage for either one. The difference is that the hybrid answer comes with an exact, inspectable calculation.

## Datasets

| Set | Cases | IDs | Input file | Reference |
|---|---|---|---|---|
| Initial | 24 | A01–A24 | `data/cases.json` | `data/reference.json` |
| Stress | 16 | B01–B16 | `data/stress_cases.json` | `data/stress_reference.json` |
| Source-derived extension | 24 | EXT01-0–EXT06-3 | `data/external/cases.json` | `data/external/reference.json` |

That makes 64 cases in total. A09 and B09 are ambiguous: their correct answer depends on interpretation. They are excluded from the primary analysis, which leaves 62 cases. They are scored separately under each alternative interpretation (see `data/reference_notes.md`). Combined exports are in `data/combined_cases.json` and `data/combined_cases.csv`. Inputs without labels are in `data/scenarios_64.json`, and the labels alone are in `data/labels_64.json`.

The initial and stress cases are AI-generated synthetic scenarios. The extension is described under [Source-derived extension](#source-derived-extension).

## Prompts and recorded runs

The six `*_prompt.md` files are the exact instructions used to produce the recorded model outputs in `runs/`. Each prompt was given to the model together with its dataset's input file. Reference labels were not shown to the model.

| Prompt | Set | Condition | Recorded output | Scored output |
|---|---|---|---|---|
| `baseline_prompt.md` | Initial | Direct | `runs/direct.json` | n/a |
| `extraction_prompt.md` | Initial | Hybrid | `runs/extracted.json` | `runs/derived.json` |
| `stress_direct_prompt.md` | Stress | Direct | `runs/stress_direct.json` | n/a |
| `stress_extract_prompt.md` | Stress | Hybrid | `runs/stress_extracted.json` | `runs/stress_derived.json` |
| `external_direct_prompt.md` | Extension | Direct | `runs/external_direct.json` | n/a |
| `external_extract_prompt.md` | Extension | Hybrid | `runs/external_extracted.json` | `runs/external_derived.json` |

The recorded runs were produced in ChatGPT Codex, with one isolated session per condition per set and the default model configuration. The model snapshot and decoding settings were not exposed. `provenance/experiment_manifest.json` records SHA-256 hashes of each prompt, input, and output.

**Do not edit the prompt files.** They document what produced the reported results. Changing one makes the package inconsistent with its own outputs. If you want different wording for new runs, add a new file (e.g. `extraction_prompt_v2.md`) and keep the original.

## Two ways to use this package

### 1. Reproduce the reported results (no model needed)

`python3 run_all.py` (or the individual steps below) reads the saved outputs in `runs/`, re-runs the checker on the saved extractions, and recomputes all scores. This is an exact, offline replay.

```sh
python3 -m unittest discover -v
python3 evaluate.py            # initial + stress sets, ambiguity sensitivity analyses
python3 evaluate_external.py   # extension set, grid context comparison
python3 export_dataset.py      # combined JSON/CSV exports
```

### 2. Run the experiment with a new model

You can run the same prompts with another model, such as a newer ChatGPT, Claude, or any other LLM. This is a **new experiment, not a replication**: results can differ between models and even between repeated runs of the same model. This package contains no API client, so calling the model is up to you.

1. Give the model one prompt plus the matching input file (e.g. `baseline_prompt.md` + `data/cases.json`). Do not include reference files, labels, or saved outputs in its context.
2. Save the response as JSON in the same shape as the recorded output:
   - Direct: an array of `{"id", "verdict", "threshold", "evidence"}`, one object per case. `threshold` is a number or `null`, and `evidence` is a list of clause IDs or `null`.
   - Hybrid: an array of `{"id", "facts"}`, where `facts` follows the field list in the extraction prompt.
3. Work in a separate copy or branch, replace the corresponding file in `runs/`, and run `python3 run_all.py` to score it. The originals remain in git history and in the provenance hashes.
4. Record the model name and version, date, decoding settings, and whether each session was fresh. Without this, the new results cannot be interpreted or compared.

To check a single hybrid extraction without the full pipeline:

```sh
python3 prototype.py --facts my_facts.json
```

`examples/facts_A01.json` shows the expected format.

## The checker

`checker.py` takes the extracted `facts` and returns the verdict, the exact threshold (as a `Fraction`), the supporting clauses, and the intermediate quantities. It expects exactly one fact for each of W, E, C and G, all with the same scope. Otherwise it returns `insufficient_information` with a reason. It does not read natural language; scope and accounting basis must be correct in the extraction. A `no_conflict` verdict applies to the encoded lower-bound model and does not guarantee actual deployment emissions.

The checker has not changed since the original runs, including for the extension.

### Checker limitations

These limitations do not change any recorded verdict. They matter when the checker receives new extractions.

- **One cap per bundle.** The checker requires exactly one fact for each of W, E, C and G, all with the same scope. The initial extraction prompt allows a cap that belongs to a different scope to be either omitted or reported under its own scope. Both choices return `insufficient_information`. This matches the reference for A21, the only case where it applies. If a bundle states both a main-scope cap and a cap for another scope, and both are reported, the checker sees two C facts and returns `insufficient_information` even though a valid main-scope cap exists.
- **Hourly caps cover 24 hours.** An hourly C fact is always multiplied by 24, which matches the prompts' definition of an hourly cap as 24 hourly allowances summed into a daily budget. An `hours` field on a C fact is ignored without warning. For example, an 8-hour allowance would produce a daily cap three times too large. The prompts do not ask for `hours` on C, and no saved extraction includes it. This applies only to C; hourly workload facts (W) use the `hours` field.
- **Unit symbols are case-sensitive.** Units must match the symbols in `checker.py` exactly (for example `kWh`, `g/kWh`). A variant such as `kwh` returns `insufficient_information`. Units are not normalized by case, because that would treat `mWh` as `MWh`.

## Scoring

For each case, the evaluators check three things: the verdict, the threshold (within 0.01 g/kWh), and the set of supporting clause IDs. They report counts of correct answers and macro-F1 over the four verdicts. If a verdict class appears in neither the reference nor the predictions of a subset, it counts as F1 = 1.0 for that class. For the stress and extension sets, the evaluators also confirm that every extracted clause ID exists in the case input.

Outputs:

- `outputs/metrics_all.json`: primary (62) and all-64 metrics for both conditions.
- `outputs/results_64.csv` and `outputs/results_64.json`: per-case expected vs. predicted answers.
- `runs/metrics.json`, `runs/external_metrics.json`: per-set metrics and sensitivity analyses.
- `outputs/replay_log.txt`: the captured output of the last replay.

## Source-derived extension

The 24 extension cases paraphrase six published NeuroHub workflow stories and use observed Great Britain grid intensities. Their workload targets, energy floors, and carbon caps are **constructed numerical acceptance criteria**. They are augmented research scenarios, not real stakeholder carbon requirements or measured NeuroHub emissions. Cases within a source family share a story and are not independent observations.

The extension has six examples per verdict. Each family contains three constructed cap variants and one control without workload, energy, and cap. The caps were deliberately selected to exercise each verdict and endpoint equality. They do not estimate how often conflicts occur in practice.

The extension was developed after seeing the original results, so it is exploratory and not an unseen validation set. The first audit found that generic workflow-unit wording was ambiguous for batch stories. Each counted unit was clarified as exactly one image operation, and both conditions were rerun in the same condition-specific sessions, which kept their earlier context. The superseded inputs, prompts, and outputs are kept in `runs/development/` and are excluded from reported scores.

`runs/grid_context_analysis.json` counts how many observed half-hour intensities exceed each finite reference threshold. Each value is treated as a candidate intensity held constant for a hypothetical day. These are context comparisons, not counts of actual daily violations or measured emissions.

### Sources and attribution

1. Fabiano Dalpiaz, *Requirements data sets (user stories)*, 2018, v1, DOI https://doi.org/10.17632/7zbk8zsd8y.1. The `g18-neurohub.txt` file was downloaded from the Zenodo mirror https://zenodo.org/records/13880060. Six original line numbers, hashes, paraphrases and modifications are recorded in `provenance/story_mapping.json`. Generic file operations are explicitly specialized to image workflows. The curator notes uncertainty concerning original story rights. This archive distributes the attributed paraphrases and mapping, not the full original NeuroHub file. The optional download script retrieves that file from its publisher.
2. National Energy System Operator (NESO), Carbon Intensity API, Great Britain, https://api.carbonintensity.org.uk, documentation https://carbon-intensity.github.io/api-definitions/, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/. The source JSON and filtered 336 half-hour records for 1 October 2026 00:00 UTC to 8 October 2026 00:00 UTC are included. The API `actual` field reports estimated generation-related intensity in **gCO2/kWh** (minimum 45, maximum 247). These are not CO2-equivalent lifecycle factors. The extension caps therefore use CO2, while the original synthetic cases keep their stated CO2e basis.

`provenance/source_manifest.json` records exact URLs, retrieval time, byte counts, and SHA-256 hashes. `fetch_sources.py` can refresh the fixed source URLs (requires internet), but upstream data can change. The included snapshot is authoritative for the recorded trial. `build_external_cases.py` regenerates the extension after downloading the original story file. `runs/external_reference_audit.md` records a separate AI-assisted arithmetic and source audit.

## Study limitations

- All three sets were created or annotated with AI assistance. Reference answers were rechecked by a separate, isolated AI execution, not by human annotators.
- The model snapshot and decoding settings for the recorded runs were not available. Repeatability across fresh generations is unknown.
- Numeric inputs are stylized or constructed. Nothing here is an operational measurement of electricity use or emissions.
- The study does not establish real-world superiority of either condition, a benefit for human reviewers, or generalization to full backlogs.

Before using the study as a journal submission, review the full manuscript and all labels, verify the submission declarations, and arrange a persistent archive if required.
