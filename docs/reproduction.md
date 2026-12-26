# Reproduction

These steps recompute every reported score from the saved LLM responses. They do not call a model, and they work offline.

## Requirements

- Python 3.10 or newer, standard library only.
- The original results were recorded with Python 3.12. The release was checked with Python 3.14 and 3.15 on macOS. Versions 3.10 to 3.13, Linux, and Windows were not tested for this release.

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

This runs 13 tests, scores all three sets, exports the combined dataset, and rewrites the reports. The final lines should match those in the [README](../README.md#usage).

The regenerated files should be identical to the recorded ones, except `outputs/replay_log.txt`, which includes the test duration. To confirm with Git:

```sh
git status --short
```

At most `outputs/replay_log.txt` should be listed. With Python 3.10 or 3.11, `runs/metrics.json` may be listed too: Python 3.12 changed how decimal numbers are summed, which alters the last digit of the macro-F1 for the alternative reading of A09 (0.958041958041958 or 0.9580419580419581). To restore the recorded log, run `git checkout -- outputs/replay_log.txt`.

## 3. Compare with the manuscript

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

A run with another model is a new experiment, not a reproduction of these results.

1. Work in a separate copy.
2. Give the model one prompt and its scenario file, without labels or saved responses. For the augmented set, first replace the case IDs with neutral ones, remove the `provenance` field, and shuffle the order (see [Limitations](limitations.md#cues-in-the-inputs)). Restore the original IDs before scoring.
3. Save the response in the same format as the matching file in `runs/`, then run `python3 run_all.py`.
4. Record the model version, date, settings, and session details.
