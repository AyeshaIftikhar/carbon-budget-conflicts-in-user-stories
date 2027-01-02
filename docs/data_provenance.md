# Data provenance

## Overview

| Set                         | Cases | Text                                                 | Numbers                            | Accounting basis |
|-----------------------------|------:|------------------------------------------------------|------------------------------------|------------------|
| Initial (A01–A24)           |    24 | AI-generated                                         | AI-generated                       | CO2e             |
| Stress (B01–B16)            |    16 | AI-generated                                         | AI-generated                       | CO2e             |
| Augmented (EXT01-0–EXT06-3) |    24 | Paraphrased public stories with constructed criteria | Constructed, except the grid range | CO2              |

No case contains measured electricity use, measured emissions, or a real stakeholder's carbon requirement.

## Synthetic sets

ChatGPT Codex generated the initial and stress scenarios. The initial cases label each clause by role. The stress cases use numbered clauses and mix in distractors, such as figures from test environments or older releases. The stress set was written after the initial results were known.

## Augmented set

### Public sources

| Source                                                                                                                                                                                               | Used for                       | Record                                                     |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------|------------------------------------------------------------|
| Dalpiaz, *Requirements data sets (user stories)*, v1, DOI [10.17632/7zbk8zsd8y.1](https://doi.org/10.17632/7zbk8zsd8y.1), file `g18-neurohub.txt` from [Zenodo](https://zenodo.org/records/13880060) | Six story themes               | `provenance/story_mapping.json`                            |
| NESO [Carbon Intensity API](https://api.carbonintensity.org.uk), Great Britain, 1–7 October 2026                                                                                                     | Grid range of 45–247 g CO2/kWh | `provenance/neso.json`, `data/external/grid_snapshot.json` |

`provenance/source_manifest.json` records the exact URLs, retrieval times, sizes, and SHA-256 hashes. Licence terms are in [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).

The grid values come from the API's `actual` field, which holds estimates for past half-hour periods. They are reported in g CO2/kWh and are not lifecycle CO2e factors.

### What was added for this study

- Stories were paraphrased, and general file operations were narrowed to images.
- **Workload targets, energy per operation, and carbon caps were all constructed.** None comes from NeuroHub.
- Caps were chosen to produce each verdict and to test equality at the ends of the grid range. The even spread of verdicts is deliberate and says nothing about how often conflicts occur in practice.

Each of the six stories has four variants:

| ID ending | Criteria      | Verdict                    |
|-----------|---------------|----------------------------|
| `-0`      | None supplied | `insufficient_information` |
| `-1`      | Lowest cap    | `always_conflict`          |
| `-2`      | Middle cap    | `conditional_conflict`     |
| `-3`      | Highest cap   | `no_conflict`              |

Variants share a story, so they are not independent observations. The ID pattern is also a potential cue to the model (see [Limitations](limitations.md#cues-in-the-inputs)).

### Wording correction

An AI-assisted audit found that "workflow units" was ambiguous for batch operations. The 18 cases with numbers were reworded so that each counted unit is exactly one image operation. The study record states that both approaches were then rerun, in the same sessions, with their earlier context still present.

The first trial is kept in `runs/development/` and is not scored. The inputs and prompts changed between the trials, but the saved responses did not: `external_direct.json` and `external_extracted.json` are byte-identical in the two trials. The files alone do not show whether the rerun reproduced the earlier responses exactly or whether they were carried over.

## Reference labels

The study record describes the synthetic labels as hand-calculated. The augmented labels are calculated by `build_external_cases.py` from the constructed values. Separate AI sessions rechecked both without access to the predictions. No independent human annotation was done.

- `data/reference.json`, `data/stress_reference.json`, `data/external/reference.json`: original labels
- `data/reference_notes.md`: the two ambiguous cases
- `runs/external_reference_audit.md`: audit of the augmented set

## Recorded LLM responses

| Set       | Approach | Prompt                       | Saved response                 |
|-----------|----------|------------------------------|--------------------------------|
| Initial   | Direct   | `baseline_prompt.md`         | `runs/direct.json`             |
| Initial   | Hybrid   | `extraction_prompt.md`       | `runs/extracted.json`          |
| Stress    | Direct   | `stress_direct_prompt.md`    | `runs/stress_direct.json`      |
| Stress    | Hybrid   | `stress_extract_prompt.md`   | `runs/stress_extracted.json`   |
| Augmented | Direct   | `external_direct_prompt.md`  | `runs/external_direct.json`    |
| Augmented | Hybrid   | `external_extract_prompt.md` | `runs/external_extracted.json` |

The runs used ChatGPT Codex with its default model. The model version and decoding settings were not exposed. According to the study record, reference labels were withheld from these sessions. `provenance/experiment_manifest.json` holds the hashes of every input, prompt, label file, and response.

The table above covers the earlier run. The [repeated runs](../added_analysis/README.md) of the augmented set used these prompts:

| Approach | Prompt                            | Saved responses                                    |
|----------|-----------------------------------|----------------------------------------------------|
| Direct   | `external_direct_prompt_rerun.md` | `added_analysis/rerun/responses/direct_run*.json`  |
| Hybrid   | `external_extract_prompt.md`      | `added_analysis/rerun/responses/extract_run*.json` |

The two direct prompts differ only in the threshold unit: g CO2e/kWh in the earlier run and g CO2/kWh in the repeated runs. `provenance/experiment_manifest.json` covers the earlier run only. Hashes for the repeated-run files are in `package_manifest.json`.

**Do not edit prompts or saved responses.** They are the record behind the reported results.

## Files changed since the original archive

The scenarios, labels, six original prompts, earlier saved responses, provenance records, evaluation outputs, and `checker.py` are identical to the supplied prototype archive. Three scripts differ, and their outputs do not:

| File                   | Change                                                                                |
|------------------------|---------------------------------------------------------------------------------------|
| `evaluate.py`          | Explicit UTF-8, and no division by zero when a verdict is absent from a subset        |
| `evaluate_external.py` | Explicit UTF-8                                                                        |
| `export_dataset.py`    | Explicit UTF-8, which prevents corrupted dashes in the exports on some Windows setups |

Documentation, repository settings, and `package_manifest.json` were also updated.
