# Methodology

## Two approaches

Each scenario set was given to an LLM in two ways:

- **Direct:** the LLM returns the verdict, threshold, and supporting clause IDs.
- **Hybrid:** the LLM only extracts quantities as structured facts. `checker.py` then calculates the verdict and threshold.

Both are scored against the same reference labels.

All three sets were used in the earlier run. The augmented set was later run again with three tools (see [Repeated runs](#repeated-runs)).

## Threshold calculation

The checker needs four facts:

| Fact | Meaning                                         | Symbol |
|------|-------------------------------------------------|--------|
| W    | Minimum successful units per day                | w      |
| E    | Minimum electricity per successful unit, in kWh | e      |
| C    | Maximum operational emissions per day, in grams | C      |
| G    | Range of grid carbon intensity, in g/kWh        | [L, U] |

The minimum daily energy is `E_day = w × e`. At grid intensity `g`, emissions are at least `E_day × g`. The requirements contradict each other when that exceeds the cap, so the threshold is:

```text
g* = C / (w × e)
```

The checker uses exact fractions, so a threshold such as 1000/3 is never rounded.

Every candidate intensity in the range is assumed to apply to all electricity used on the day in question.

## Verdict rules

| Verdict                    | Rule                                                |
|----------------------------|-----------------------------------------------------|
| `always_conflict`          | L > g*                                              |
| `conditional_conflict`     | L ≤ g* < U                                          |
| `no_conflict`              | U ≤ g*                                              |
| `insufficient_information` | The facts are missing, incompatible, or unsupported |

**Equality is allowed.** Emissions exactly at the cap meet the requirement, so a conflict exists only strictly above g*:

- If g* equals the top of the range, the verdict is `no_conflict` (for example B15 and EXT02-3).
- If g* equals the bottom of a wider range, the verdict is `conditional_conflict` (for example EXT05-2).

If the minimum daily energy is zero, there is no finite threshold and the verdict is `no_conflict`.

`no_conflict` means that no contradiction was demonstrated within the encoded bounds. It does not guarantee that a deployment will meet its budget.

## Unit and period handling

| Quantity       | Accepted units                |
|----------------|-------------------------------|
| Energy         | `mWh`, `Wh`, `kWh`, `J`, `kJ` |
| Carbon mass    | `g`, `kg`                     |
| Grid intensity | `g/kWh`, `kg/kWh`, `g/MWh`    |

- Hourly workloads are multiplied by their stated number of hours, or by 24 if none is given.
- Hourly carbon caps are always multiplied by 24.
- Hourly values are accepted only when marked as uniform.
- The checker does not convert between CO2 and CO2e, and does not check which one is meant. Whoever extracts the facts must keep the cap and grid range on the same basis.

## Missing or unusable information

The checker returns `insufficient_information`, a null threshold, and one of these reasons:

| Reason                            | Cause                                                 |
|-----------------------------------|-------------------------------------------------------|
| `missing_or_duplicate_clauses`    | There is not exactly one fact each for W, E, C, and G |
| `unspecified_scope`               | A scope label is empty or not text                    |
| `incompatible_scopes`             | The four scope labels differ                          |
| `unsupported_or_invalid_quantity` | A unit, period, or number cannot be used              |
| `invalid_grid_interval`           | The top of the grid range is below the bottom         |

Nothing is estimated to fill a gap. For example, a peak power reading is not converted into energy, and a weekly target is not divided into days.

The checker compares scope labels only. It cannot tell whether a label reflects the original story correctly.

## Facts file format

A facts file is a JSON list of four facts, or an object with a `facts` list. This is [`examples/facts_A01.json`](../examples/facts_A01.json) in compact form:

```json
{
  "facts": [
    {"id": "W", "scope": "main", "value": 10000, "period": "day", "uniform": true},
    {"id": "E", "scope": "main", "value": 0.2, "unit": "Wh", "per": 1},
    {"id": "C", "scope": "main", "value": 0.8, "unit": "kg", "period": "day", "uniform": true},
    {"id": "G", "scope": "main", "low": 250, "high": 600, "unit": "g/kWh"}
  ]
}
```

- `per` is the number of successful units the energy figure covers.
- `hours` is optional, and applies only to an hourly workload.
- `source` is optional, and records the original clause number.
- Use the same `scope` text only for facts about the same deployment and reporting boundary.

## Scoring

- **Verdict:** must match the reference exactly.
- **Threshold:** must be within 0.01 g/kWh. This is counted only for cases with a finite reference threshold.
- **Evidence:** the set of clause IDs must match exactly, in any order. This is counted for the same cases.
- **Joint:** verdict, threshold, and evidence are all correct, including nulls where expected.
- **Macro-F1:** the unweighted mean of the F1 scores for the four verdicts.

## Ambiguous cases

A09 and B09 were identified as ambiguous when a separate AI session rechecked the reference answers without seeing the predictions. They are excluded from primary scoring because a single "correct" answer would reward one reading over another. Their original labels are unchanged.

| Case | Original reading                                                         | Alternative reading                                                                                                           |
|------|--------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------|
| A09  | A weekly target does not set a daily minimum: `insufficient_information` | If one intensity applies all week, at least one day must process 5,000 images: `conditional_conflict` above 1000/3 g CO2e/kWh |
| B09  | The 260 W peak is only an observation: `insufficient_information`        | If 260 W is a guaranteed limit, a full day emits at most 1,622.4 g CO2e, below the 2,400 g cap: `no_conflict`                 |

Both approaches gave the original reading. Under the alternative readings, each scores 23/24 on the initial set and 15/16 on the stress set. See [`data/reference_notes.md`](../data/reference_notes.md) and `runs/metrics.json`.

## Grid context analysis

For the augmented set, `evaluate_external.py` counts how many of the 336 historical half-hour intensities exceed each threshold. For EXT03-2, 155 values exceed 150 g CO2/kWh and one equals it.

Each value is treated as if it held for a whole hypothetical day. The counts describe possible grid conditions, not actual days on which a budget was exceeded.

## Repeated runs

The 24 augmented cases were given to ChatGPT, Gemini, and Claude in new chats, once per tool for each approach. `added_analysis/rerun/make_packets.py` prepared the inputs:

- Case IDs were replaced with random codes, and the order was shuffled with a fixed seed.
- The `family`, `source_record`, and `provenance` fields were removed. The case wording, scope, and context were not changed.
- The direct prompt asked for the threshold in g CO2/kWh instead of g CO2e/kWh. The hybrid prompt was not changed.

`score_rerun.py` restores the original IDs and uses `checker.py` for the hybrid approach. It applies the verdict, threshold, evidence, and joint rules above, and does not report macro-F1.

## Baseline without an LLM

`added_analysis/scripts/text_rule_baseline.py` reads the quantities in the augmented cases with regular expressions and applies the same verdict rules. It was written after seeing the case wording, so it shows how regular the cases are, not how well rules would work on other stories. It also checks how many verdicts can be guessed from the last digit of the original case ID.

## Daily intensity analysis

`added_analysis/scripts/daily_intensity_analysis.py` uses the same 336 half-hour values, but calculates one load-weighted intensity per UTC day under three stylised schedules:

| Schedule   | Electricity use                                                       |
|------------|-----------------------------------------------------------------------|
| `even`     | Equal in all 48 half-hours                                            |
| `cleanest` | Equal in the 24 lowest-intensity half-hours, chosen with hindsight    |
| `dirtiest` | Equal in the 24 highest-intensity half-hours                          |

A day is counted when its load-weighted intensity is strictly above the threshold. The schedules are illustrations, not measured electricity use.
