# Reference interpretation notes

For each complete bundle, normalize the minimum daily workload to successful units per day, electricity to kWh per successful unit, and the daily cap to grams. Divide the cap by the resulting energy floor. The conflict holds strictly above that intensity for the inclusive emissions cap.

The reference scenarios were authored with explicit hand-calculated expected answers. A second, isolated AI execution independently rechecked the arithmetic, scope, and source selection with the model predictions withheld. Every finite threshold was confirmed. Two cases were flagged for ambiguity and excluded from the primary comparisons.

- **A09**. The daily-only rubric treats the weekly target as insufficient to establish a single daily workload floor. If one candidate intensity applies across the whole week, a pigeonhole argument gives a conflict above 1000/3 g CO₂e/kWh. The alternate reference is conditional conflict with all four clauses as evidence.
- **B09**. A reported 260 W peak is treated as an observation. If instead it is a guaranteed whole-workflow ceiling, even 24 hours at that ceiling produce at most 1,622.4 g CO₂e at the highest allowed grid intensity. The alternate reference is no conflict with no finite lower-bound threshold.

Supported quantities are stylized inputs. Neither the cases nor the audit constitute empirical measurements of electricity use or emissions.
