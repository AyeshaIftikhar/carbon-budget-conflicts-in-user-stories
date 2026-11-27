Quick start: open START_HERE.md and run `python3 run_all.py` to replay all 64 cases.

# Conditional carbon budget conflicts in agile user stories

Replication materials for the original research manuscript draft.

## Replay the recorded trial

Python 3.12 was used. No third-party packages, credentials, or network access are required to reproduce the recorded results.

```sh
python3 -m unittest discover -v
python3 evaluate.py
```

The original evaluator reads the four saved model outputs, recomputes the structured predictions, and writes the derived JSON and case-level metrics to `runs/`. The primary analyses are `primary` and `stress_primary`. The remaining analyses include the two cases whose labels depend on interpretation. See `data/reference_notes.md` for the alternative assumptions.

- `data/cases.json` and `data/stress_cases.json` contain the exact model inputs.
- `data/reference.json` and `data/stress_reference.json` contain the reference answers. A rational number is encoded as a string when needed.
- The four prompt Markdown files contain the experimental instructions.
- `runs/direct.json`, `runs/extracted.json`, `runs/stress_direct.json`, and `runs/stress_extracted.json` are the original recorded model outputs. The first two are for the initial set.
- `checker.py` accepts the observations emitted by the extraction prompt and returns the deterministic verdict and a trace where the input permits calculation. A no-conflict verdict is scoped to the encoded model.

## Check another requirements bundle

Use the appropriate extraction prompt with a new bundle and pass the resulting `facts` list to `check(facts)`. The checker expects one scope-compatible fact for each of W (daily successful workload floor), E (electricity floor per successful unit), C (daily operational emissions cap), and G (grid intensity interval). It returns exact Fraction values for derived quantities.

The original comparison used one isolated ChatGPT Codex execution per condition per set with the inherited default model configuration. The model snapshot and decoding settings were not exposed. The exact replay uses the saved outputs. Fresh model generations may differ. The reference scenarios and initial annotations were created with AI assistance and independently rechecked by an isolated AI execution. The pilot did not include human annotators or operational measurements.

Before using the study as a journal submission, review the full manuscript and all labels, verify the submission declarations, and arrange a persistent archive if required.

## Source-derived extension and AI-generated sets

The complete benchmark contains **64 cases**, exported in `data/combined_cases.json` and `data/combined_cases.csv`. The original 24 initial and 16 stress scenarios are AI-generated synthetic cases. The added 24 cases contain paraphrases of six published NeuroHub workflow stories, observed Great Britain grid contexts, and **constructed numerical acceptance criteria**. They are augmented research scenarios, not real stakeholder carbon requirements or measured NeuroHub emissions. Two original ambiguous cases remain excluded from primary scoring. Cases within a source family share a story and are not independent observations.

The extension has six examples per verdict: always conflict, conditional conflict, no conflict, and insufficient information. Each family contains three constructed cap variants and one control without workload, energy, and cap. The caps were deliberately selected to exercise these verdicts and endpoint equality. They do not estimate the real prevalence of conflicts.

Run all saved results and export the combined dataset:

```sh
python3 -m unittest discover -v
python3 evaluate.py
python3 evaluate_external.py
python3 export_dataset.py
```

Sources and attribution:

1. Fabiano Dalpiaz, *Requirements data sets (user stories)*, 2018, v1, DOI https://doi.org/10.17632/7zbk8zsd8y.1. Downloaded the `g18-neurohub.txt` file from the detailed Zenodo mirror https://zenodo.org/records/13880060. Six original line numbers, hashes, paraphrases and modifications are recorded in `provenance/story_mapping.json`. Generic file operations are explicitly specialized to image workflows. The curator notes uncertainty concerning original story rights. This archive distributes the attributed paraphrases and mapping, not the full original NeuroHub file. The optional download script retrieves that file from its publisher.
2. National Energy System Operator (NESO), Carbon Intensity API, Great Britain, https://api.carbonintensity.org.uk, documentation https://carbon-intensity.github.io/api-definitions/, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/. The source JSON and filtered 336 half-hour records for 1 October 2026 00:00 UTC to 8 October 2026 00:00 UTC are included. The API `actual` field reports estimated generation-related intensity in **gCO2/kWh**. Minimum 45, maximum 247. These values are not CO2-equivalent lifecycle factors. The augmented caps use CO2 consistently. The original hypothetical cases retain their stated CO2e basis.

`provenance/source_manifest.json` records exact URLs, retrieval time, byte counts, and SHA256 hashes. `fetch_sources.py` can refresh the fixed source URLs, but upstream data can change. The included snapshot is authoritative for the recorded trial. `build_external_cases.py` regenerates the extension after downloading the original story file, with deliberately constructed caps and expected labels. `runs/external_reference_audit.md` records a separate AI-assisted arithmetic/source audit, not human annotation.

`runs/grid_context_analysis.json` counts which observed half-hour intensity values exceed each finite reference threshold. Each value is treated as a **candidate intensity held constant for a hypothetical day's workload**. These are context comparisons, not counts of actual daily violations, scheduled workload simulations, or measured emissions.

The first extension audit found generic workflow-unit wording ambiguous for batch stories. We clarified each counted unit as exactly one image operation and reran both conditions. Superseded inputs, prompts and responses remain in `runs/development/`; they are excluded from reported scores. The final reruns reused the same condition-specific isolated sessions, retaining their earlier context. The extension was developed after seeing the original ceiling results. It is exploratory, and not an unseen independent validation set. The checker itself was not changed for the extension.

No fresh model call or network access is required to replay the saved outputs. New model generations require the provided prompts and a separately configured model. Exact snapshot, decoding parameters and repeatability across fresh generations were not available in these Codex sessions. All three sets received AI-assisted creation/annotation. The study does not establish real-world superiority, human review benefit, or generalization to full backlogs.
