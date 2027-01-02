# Reproduction

These steps recompute every reported score from the saved LLM responses. They do not call a model, and they work offline.

## Requirements

- Python 3.10 or newer, standard library only. The optional figure script also needs matplotlib.
- The original results were recorded with Python 3.12. The release was checked with Python 3.14 and 3.15 on macOS. Versions 3.10 to 3.13, Linux, and Windows were not tested for this release.
- The scripts in `added_analysis/` were checked with Python 3.15 and matplotlib 3.11 on macOS.

On Windows, use `python` or `py` in place of `python3`.

## 1. Check file integrity

Do this before running anything else:

```sh
python3 -c "import hashlib,json; m=json.load(open('package_manifest.json'))['files_sha256']; print([p for p in m if hashlib.sha256(open(p,'rb').read()).hexdigest()!=m[p]] or 'All files match')"
```

Expected output: `All files match`.

## 2. Run the full evaluation

```sh
python3 run_all.py
```

This runs 13 tests, scores all three sets from the earlier run, exports the combined dataset, and rewrites the reports. The final lines should match those in the [README](../README.md#usage).

The regenerated files should be identical to the recorded ones, except `outputs/replay_log.txt`, which includes the test duration. To confirm with Git:

```sh
git status --short
```

At most `outputs/replay_log.txt` should be listed. With Python 3.10 or 3.11, `runs/metrics.json` may be listed too: Python 3.12 changed how decimal numbers are summed, which alters the last digit of the macro-F1 for the alternative reading of A09 (0.958041958041958 or 0.9580419580419581). To restore the recorded log, run `git checkout -- outputs/replay_log.txt`.

## 3. Score the repeated runs

`run_all.py` does not cover the repeated runs or the other added analyses. Run them separately:

```sh
python3 added_analysis/rerun/score_rerun.py .
python3 added_analysis/scripts/text_rule_baseline.py .
python3 added_analysis/scripts/daily_intensity_analysis.py .
```

| Script                        | Expected result                                                                                     |
|-------------------------------|-----------------------------------------------------------------------------------------------------|
| `score_rerun.py`              | Each of the six runs: verdicts 24/24, thresholds 18/18, clauses 18/18, all correct 24/24            |
| `text_rule_baseline.py`       | Text-rule verdicts 24/24 and finite thresholds 18/18; ID-digit verdicts 24/24                       |
| `daily_intensity_analysis.py` | One line for each of the 18 cases with a finite threshold                                           |

To redraw the figures, run this after `daily_intensity_analysis.py`:

```sh
python3 -m pip install matplotlib
python3 added_analysis/scripts/make_figures.py
```

These scripts write only inside `added_analysis/`. The JSON and CSV files should be identical to the recorded ones. The figures may differ in their exact bytes with another matplotlib version, in which case the integrity check in step 1 will list them. To restore them, run `git checkout -- added_analysis/figures`.

## 4. Compare with the manuscript

The main results come from the earlier run. Scores for the repeated runs are in `added_analysis/rerun/rerun_results.json`.

| Manuscript result                | Where to find it                                                                    |
|----------------------------------|-------------------------------------------------------------------------------------|
| Main results on 62 cases         | `primary_62` in `outputs/metrics_all.json`                                          |
| Results for each set             | `primary` and `stress_primary` in `runs/metrics.json`; `runs/external_metrics.json` |
| Alternative reading of A09       | `all_fixed_week_intensity` in `runs/metrics.json`                                   |
| Alternative reading of B09       | `stress_peak_as_power_ceiling` in `runs/metrics.json`                               |
| Grid values above each threshold | `runs/grid_context_analysis.json`                                                   |
| Answers for each case            | `outputs/results_64.csv`                                                            |

`runs/combined_summary.json` is a recorded summary that no script regenerates. Its totals match `outputs/metrics_all.json`.

## Run steps separately

```sh
python3 -m unittest discover -v
python3 evaluate.py
python3 evaluate_external.py
python3 export_dataset.py
```

## Inspect the checker

```sh
python3 prototype.py --list
python3 prototype.py --case B08
python3 prototype.py --all --output outputs/checker_replay_64.json
python3 prototype.py --facts examples/facts_A01.json
```

Exact fractions are written as text, such as `"1000/3"`.

## Optional: rebuild the augmented set

This needs a network connection and overwrites tracked files, so use a separate copy:

```sh
python3 fetch_sources.py
python3 build_external_cases.py
```

On 26 December 2026, both sources still matched their recorded hashes, and the rebuilt scenarios, labels, and story mapping were identical to those included here. Only the retrieval times in `provenance/source_manifest.json` changed. The publishers may change their data later. The included snapshot is the version used in the study.

## Running a new model

A run with another model is a new experiment, not a reproduction of these results. Work in a separate copy.

### Augmented set, as in the repeated runs

1. Start a new chat with memory off. Paste all of `added_analysis/rerun/1_paste_direct.txt` for the direct approach, or `2_paste_extract.txt` for the hybrid approach. Use a separate chat for each. These files already have neutral IDs, a shuffled order, and no `provenance` field.
2. Do not give the model the ID map, the labels, or any saved response.
3. Save the JSON reply in `added_analysis/rerun/responses/` under the next free number, such as `direct_run4.json` or `extract_run4.json`. Do not correct any answers. Keep the raw reply too if you reformat it.
4. Run `python3 added_analysis/rerun/score_rerun.py .`. It stops if a case is missing or duplicated.
5. Add a row to `added_analysis/rerun/RUN_LOG.md` with the model version, date, settings, and session details. Keep every run, including low-scoring ones.

To measure variation within one model, run the same model several times.

### Any set, through the main evaluation

1. Give the model one prompt and its scenario file, without labels or saved responses. For the augmented set, first replace the case IDs with neutral ones, remove the `provenance` field, and shuffle the order (see [Limitations](limitations.md#cues-in-the-inputs)). Restore the original IDs before scoring.
2. Save the response in the same format as the matching file in `runs/`, then run `python3 run_all.py`.
3. Record the model version, date, settings, and session details.
