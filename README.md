# Carbon budget conflicts in user stories

Prototype, scenarios, and recorded results for the manuscript:

> **Detecting Conditional Carbon Budget Conflicts in Agile User Stories by Identifying the Grid Carbon Intensity at Which Requirements Become Infeasible**
>
> Ayesha Iftikhar, Ayan Tufail, and Arfan Arshad
> University of Management and Technology, Lahore, Pakistan

## The problem

An agile team may require a minimum daily workload and also cap daily carbon emissions. Each requirement can look reasonable alone, yet the two become impossible to meet together once the electricity grid is carbon intensive enough.

The prototype finds the grid carbon intensity at which that happens. A large language model (LLM) extracts the quantities from the acceptance criteria. A deterministic Python checker then converts units, compares scope labels, calculates the threshold, and records the clauses behind it. The study compares this hybrid approach with asking an LLM for the answer directly.

## Research questions

1. **RQ1.** What is the accuracy of direct LLM reasoning and an LLM-assisted deterministic checker for the four modeled feasibility outcomes?
2. **RQ2.** How accurately can these approaches calculate the grid carbon intensity threshold above which the requirements become infeasible and identify the clauses supporting that calculation?
3. **RQ3.** How do the missing acceptance criteria, ambiguous requirements, and changes in grid carbon intensity affect the interpretation of carbon budget conflicts?

RQ3 is exploratory. The study did not measure automatic ambiguity detection or benefits for analysts.

## Worked example

Scenario A01 contains these criteria:

| Input           | Value                          |
|-----------------|--------------------------------|
| Workload        | At least 10,000 images per day |
| Energy per unit | At least 0.2 Wh per image      |
| Carbon budget   | At most 0.8 kg CO2e per day    |
| Grid range      | 250–600 g CO2e/kWh             |

```text
Minimum energy = 10,000 × 0.2 Wh       = 2 kWh per day
Threshold      = 800 g CO2e ÷ 2 kWh    = 400 g CO2e/kWh
```

At 400 g CO2e/kWh the budget is exactly met, which is allowed. Above 400 the workload cannot fit within the budget. Because 400 lies inside the grid range, the verdict is `conditional_conflict`.

| Verdict                    | Meaning                                                      |
|----------------------------|--------------------------------------------------------------|
| `always_conflict`          | The budget cannot be met anywhere in the grid range          |
| `conditional_conflict`     | The budget cannot be met in the upper part of the grid range |
| `no_conflict`              | No contradiction was demonstrated within the encoded bounds  |
| `insufficient_information` | The criteria do not supply a comparable set of quantities    |

**`no_conflict` does not guarantee real-world compliance.** The workload and energy figures are minimums, so actual use and emissions can be higher.

## Installation

You need Python 3.10 or newer and nothing else. The code uses only the standard library, so there are no packages to install, and evaluation needs no API key or network access. The one exception is the optional figure script in `added_analysis/`, which needs matplotlib.

Clone or download the repository, then open a terminal in its folder. On Windows, use `python` or `py` in place of `python3`.

## Usage

**Run all tests and evaluate the earlier run:**

```sh
python3 run_all.py
```

The summary should end with:

```text
Included: 24 initial + 16 stress + 24 augmented = 64 cases.
Primary analysis: 62 cases; A09 and B09 retained for sensitivity analysis.
direct: verdicts 62/62; finite thresholds 48/48; exact evidence 48/48; macro-F1 1.0000
hybrid: verdicts 62/62; finite thresholds 48/48; exact evidence 48/48; macro-F1 1.0000
Reports: outputs/results_64.csv, outputs/results_64.json, outputs/metrics_all.json
```

**Score the repeated runs and run the added analyses:**

```sh
python3 added_analysis/rerun/score_rerun.py .
python3 added_analysis/scripts/text_rule_baseline.py .
python3 added_analysis/scripts/daily_intensity_analysis.py .
```

`run_all.py` does not include these. Each of the six repeated runs should show `all correct 24/24`. To redraw the figures as well:

```sh
python3 -m pip install matplotlib
python3 added_analysis/scripts/make_figures.py
```

**Inspect individual cases:**

```sh
python3 prototype.py --list
python3 prototype.py --case A01
python3 prototype.py --case EXT03-2
```

**Evaluate your own structured facts file:**

```sh
python3 prototype.py --facts examples/facts_A01.json
```

Replace the example with your own file in the same format. The fields are described in [docs/methodology.md](docs/methodology.md#facts-file-format).

> **Evaluation replays saved LLM responses.** Nothing here calls a model or reads new narrative text. To analyse a new user story, you must first turn it into a facts file, by hand or with a model of your choice.

## Dataset

| Set       | Cases | IDs             | Origin                                                                   | Threshold unit |
|-----------|------:|-----------------|--------------------------------------------------------------------------|----------------|
| Initial   |    24 | A01–A24         | AI-generated synthetic scenarios                                         | g CO2e/kWh     |
| Stress    |    16 | B01–B16         | AI-generated synthetic scenarios with distracting or outdated figures    | g CO2e/kWh     |
| Augmented |    24 | EXT01-0–EXT06-3 | Six paraphrased NeuroHub stories with historical Great Britain grid data | g CO2/kWh      |

**The numbers in the augmented cases are constructed.** Their workload targets, energy assumptions, and carbon caps are research assumptions made for this study. They are not NeuroHub requirements or measurements. Only the story themes and grid data come from public sources.

**CO2 and CO2e are not interchangeable.** CO2 counts carbon dioxide alone. CO2e also counts other greenhouse gases, converted to their carbon dioxide equivalent. The synthetic sets state their figures in CO2e. The augmented set uses CO2 because its grid data does. Each set keeps its own unit, and no conversion is made between them.

**Two ambiguous cases, A09 and B09, are kept but not scored in the primary analysis.** Each has two defensible answers:

- **A09** gives a weekly workload but a daily budget, without saying how work is spread over the week.
- **B09** reports a 260 W peak that could be either a past observation or a guaranteed limit.

The primary analysis therefore uses 62 cases. Both cases are scored separately under each reading.

## Results

**These are the results of the earlier run.** Later runs are reported under [Repeated runs](#repeated-runs).

Both approaches gave the same results on the 62 primary cases:

| Set       |  Verdicts | Finite thresholds | Exact clause sets | Macro-F1 |
|-----------|----------:|------------------:|------------------:|---------:|
| Initial   |     23/23 |             18/18 |             18/18 |     1.00 |
| Stress    |     15/15 |             12/12 |             12/12 |     1.00 |
| Augmented |     24/24 |             18/18 |             18/18 |     1.00 |
| **Total** | **62/62** |         **48/48** |         **48/48** | **1.00** |

**The hybrid approach did not outperform direct LLM reasoning.** What it adds is a stored calculation that can be inspected and rerun. Whether that helps analysts was not tested.

Read these scores with care:

- The scenarios are small, structured, and built around a single formula. Perfect scores here do not predict performance on real backlogs.
- Reference labels were checked with AI assistance, not by independent human annotators.
- Each score reflects one recorded response. The model version and settings were not available.
- In the augmented set, the last digit of each case ID corresponds to its verdict, which could have given the model a cue.
- The recorded final responses for the augmented set are byte-identical to those from an earlier, superseded trial.

The model covers operational electricity emissions only. It is not a complete Software Carbon Intensity (SCI) assessment, which also includes embodied emissions.

[docs/limitations.md](docs/limitations.md) gives the full list.

### Repeated runs

The 24 augmented cases were later run again in new chats with ChatGPT, Gemini, and Claude, once per tool for each approach. Case IDs were replaced with neutral codes, the order was shuffled, and the `provenance` field was removed.

The direct runs used `external_direct_prompt_rerun.md`, which asks for the threshold in g CO2/kWh to match the cases. The earlier run used `external_direct_prompt.md`, which says g CO2e/kWh and is otherwise the same. The hybrid approach used the same prompt, `external_extract_prompt.md`, in the earlier and repeated runs.

| Approach | Runs |      Verdicts | Finite thresholds | Exact clause sets |
|----------|-----:|--------------:|------------------:|------------------:|
| Direct   |    3 | 24/24 in each |     18/18 in each |     18/18 in each |
| Hybrid   |    3 | 24/24 in each |     18/18 in each |     18/18 in each |

There were no mismatches, and again neither approach did better. These runs do not measure variation within one model, and two of the direct replies, logged as ChatGPT and Claude, are byte-identical; the authors confirm that they come from separate chats. A simple text-matching baseline without an LLM also gets 24/24 verdicts and 18/18 thresholds, so the cases are too regular to separate methods. The initial and stress sets were not rerun.

[added_analysis/README.md](added_analysis/README.md) lists the scores for every run and explains how to reproduce them.

## Repository guide

| Path                                          | Contents                                                               |
|-----------------------------------------------|------------------------------------------------------------------------|
| `checker.py`                                  | Unit conversion, threshold calculation, and verdict rules              |
| `prototype.py`                                | Command-line tool for inspecting cases and facts files                 |
| `run_all.py`                                  | Runs all tests and evaluates the earlier run                           |
| `evaluate.py`, `evaluate_external.py`         | Scoring for the synthetic and augmented sets                           |
| `export_dataset.py`                           | Builds the combined dataset files                                      |
| `test_*.py`                                   | Tests                                                                  |
| `*_prompt.md`                                 | The six prompts used for the earlier run                               |
| `external_direct_prompt_rerun.md`             | Direct prompt used for the repeated runs                               |
| `data/scenarios_64.json`                      | All 64 scenario inputs, without labels                                 |
| `data/labels_64.json`                         | All 64 reference labels                                                |
| `data/`                                       | Original scenario and reference files, combined exports, and grid data |
| `runs/`                                       | Saved LLM responses, checker results, metrics, and audit               |
| `runs/development/`                           | Superseded first trial of the augmented set, not scored                |
| `outputs/`                                    | Combined reports for all 64 cases                                      |
| `provenance/`                                 | Sources, hashes, story mapping, and run records                        |
| `examples/`                                   | Sample facts file                                                      |
| `added_analysis/`                             | Repeated runs, baseline without an LLM, daily intensity, and figures   |
| `fetch_sources.py`, `build_external_cases.py` | Optional rebuild of the augmented set; needs a network connection      |
| `START_HERE.md`                               | Short walkthrough for VS Code                                          |
| `package_manifest.json`                       | SHA-256 hashes of the package files                                    |

`data/combined_cases.json` and `data/combined_cases.csv` contain inputs **and** labels. Do not give them to a model you are evaluating.

## Documentation

- [Methodology](docs/methodology.md): calculation, verdict rules, missing information, and scoring
- [Data provenance](docs/data_provenance.md): sources, augmentation, and recorded runs
- [Reproduction](docs/reproduction.md): step-by-step replay and integrity checks
- [Added analyses](added_analysis/README.md): repeated runs, baseline without an LLM, daily intensity, and figures
- [Limitations](docs/limitations.md): what the results do and do not show
- [Release notes](RELEASE_NOTES.md) and [release checklist](docs/release_checklist.md)

## Citation and licence

Citation details are in [CITATION.cff](CITATION.cff). No DOI has been assigned yet.

Copyright 2026 Ayesha Iftikhar, Ayan Tufail, and Arfan Arshad.

| Material                                                                                           | Licence                   |
|----------------------------------------------------------------------------------------------------|---------------------------|
| Code (`*.py`)                                                                                      | [MIT](LICENSE)            |
| Everything else, including scenarios, labels, prompts, saved responses, results, and documentation | [CC BY 4.0](LICENSE-DATA) |

These licences cover the authors' own work. Third-party material keeps its own terms, listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
