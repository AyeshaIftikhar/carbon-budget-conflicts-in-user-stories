# Added analyses

Analyses added after the earlier run of the study: repeated LLM runs on the 24 augmented (story-based) cases, a baseline that uses no LLM, and a daily grid-intensity analysis. Nothing here changes `checker.py`, `data/`, `runs/`, `outputs/` or `provenance/`.

## Repeated-run scores

Each run covers all 24 augmented cases, of which 18 have a finite threshold.

| Run            | Condition | Tool and model, as logged | Verdicts | Thresholds | Clause sets | All correct | Mismatches |
|----------------|-----------|---------------------------|---------:|-----------:|------------:|------------:|-----------:|
| `direct_run1`  | Direct    | ChatGPT, GPT-6.2          |    24/24 |      18/18 |       18/18 |       24/24 |          0 |
| `direct_run2`  | Direct    | Gemini, Auto              |    24/24 |      18/18 |       18/18 |       24/24 |          0 |
| `direct_run3`  | Direct    | Claude, Auto - Opus 5.6   |    24/24 |      18/18 |       18/18 |       24/24 |          0 |
| `extract_run1` | Hybrid    | ChatGPT, GPT-6.2          |    24/24 |      18/18 |       18/18 |       24/24 |          0 |
| `extract_run2` | Hybrid    | Gemini, Auto              |    24/24 |      18/18 |       18/18 |       24/24 |          0 |
| `extract_run3` | Hybrid    | Claude, Auto - Opus 5.6   |    24/24 |      18/18 |       18/18 |       24/24 |          0 |

A threshold counts as correct within 0.01 g CO2/kWh. A clause set must match exactly. "All correct" requires the verdict, threshold, and clauses to be right together; where information is insufficient, the threshold and clauses must be empty.

### Prompts used

| Run                  | Direct prompt                     | Hybrid prompt                |
|----------------------|-----------------------------------|------------------------------|
| Earlier run          | `external_direct_prompt.md`       | `external_extract_prompt.md` |
| All repeated runs    | `external_direct_prompt_rerun.md` | `external_extract_prompt.md` |

The two direct prompts differ only in the threshold unit: g CO2e/kWh in the earlier run and g CO2/kWh in the repeated runs, to match the cases. `make_packets.py` reads `external_direct_prompt.md` and makes this change itself, giving the same text as `external_direct_prompt_rerun.md`.

### Reading these scores

- **One run per tool and condition.** The three runs in each condition come from three different tools. They do not measure how much one model varies between runs.
- **Identical replies.** `direct_run1.json` and `direct_run3.json` are byte-identical. They are logged as ChatGPT and Claude, and the authors confirm that they come from separate chats. All three direct replies contain the same answers, which also match `runs/external_direct.json` from the earlier run. `extract_run1` and `extract_run2` contain the same facts. `extract_run3` differs only by adding `hours: 24` to the workload facts. The authors formatted the JSON after pasting, which removed any differences in layout. Replies with the same answers can therefore become identical files.
- **No original chats.** All six runs used temporary chats that were not kept, so the formatted files cannot be checked against the raw replies.
- **Simple rules also score 24/24.** The text-rule baseline below gets every verdict and threshold right without an LLM, so these cases cannot separate strong methods from weak ones.
- **Some cues remain.** The packets remove the case-ID, order, and `provenance` cues. The supporting clauses are still always 2, 3, 4, and 5, and the control cases still state that quantities are missing.
- **Default settings.** The run log records that no settings were changed. The default values themselves are not recorded. Gemini was set to "Auto" and did not show the exact model.

## Files

| Path                                          | Contents                                                                           |
|-----------------------------------------------|------------------------------------------------------------------------------------|
| `rerun/make_packets.py`                       | Builds the two paste files and the ID map: neutral IDs, shuffled order, cues removed |
| `rerun/1_paste_direct.txt`                    | Prompt and cases for the direct condition                                          |
| `rerun/2_paste_extract.txt`                   | Prompt and cases for the hybrid condition                                          |
| `rerun/id_map_DO_NOT_SHARE_WITH_MODEL.json`   | Maps neutral IDs to original case IDs                                              |
| `rerun/responses/`                            | Six saved replies, with JSON formatted after pasting; do not edit                  |
| `rerun/RUN_LOG.md`                            | Tool, model, and session details for each run                                      |
| `rerun/score_rerun.py`                        | Scores the replies, using `checker.py` for the hybrid condition                    |
| `rerun/rerun_results.json`                    | Scores and mismatches written by `score_rerun.py`                                  |
| `scripts/text_rule_baseline.py`               | Regular-expression baseline, and a check of verdicts guessed from the ID's last digit |
| `scripts/text_rule_baseline_results.csv`      | Baseline result for each case                                                      |
| `scripts/daily_intensity_analysis.py`         | Compares thresholds with daily grid intensity under three electricity schedules    |
| `scripts/daily_intensity.csv`                 | Daily minimum, maximum, and schedule averages for 1–7 October 2026                 |
| `scripts/threshold_exceedance.csv`            | Half-hours and days above each finite threshold                                    |
| `scripts/make_figures.py`                     | Draws both figures; Figure 2 reads the two CSV files above                         |
| `figures/figure1_workflow.png`                | The direct and structured (hybrid) conditions                                      |
| `figures/figure2_daily_intensity.png`         | Daily intensity against the conditional-conflict thresholds                        |

## How to run

From the repository folder:

```sh
python3 added_analysis/rerun/score_rerun.py .
python3 added_analysis/scripts/text_rule_baseline.py .
python3 added_analysis/scripts/daily_intensity_analysis.py .
python3 added_analysis/scripts/make_figures.py
```

Only `make_figures.py` needs a package: `python3 -m pip install matplotlib`. Run it after `daily_intensity_analysis.py`. No script calls a model.

`python3 added_analysis/rerun/make_packets.py .` rebuilds the paste files and ID map. It uses a fixed random seed, so the output is the same each time. It is not needed for scoring.

## Other results

**Baseline without an LLM.** The text rules get 24/24 verdicts and 18/18 finite thresholds. Guessing the verdict from the last digit of the original case ID also gets 24/24. The rules were written after seeing the case wording, so this shows how templated the cases are, not that the rules generalise.

**Daily intensity.** Judging each day by its mean intensity, rather than using the half-hourly range, changes two of the 18 finite cases, EXT01-2 and EXT05-2, from conditional to always in conflict.
