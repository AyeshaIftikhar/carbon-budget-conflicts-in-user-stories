The inputs include a source-derived user story and accompanying acceptance criteria. The story narrates the workflow. Its acceptance criteria state the workload in successful workflow units and the energy in the equivalent image operation for that workflow. Use each case context as stated, including the emissions accounting basis.

Using only each case's named scope and numbered clauses, extract current, scope-compatible observations for minimum daily successful work, lower bound on electricity per successful work, upper cap on emissions, and grid intensity. Ignore stale, unapproved, unrelated, or wrong-scope figures. Do not calculate a threshold or verdict. Do not invent values. Return one JSON result per case with id and facts (array). Each fact contains id (semantic role W, E, C, or G), source (original clause number as a string), scope (use "target" for facts in the named target scope), and the fields below. Omit unsupported facts. Transcribe quantities exactly; normalize unit spelling only.
W: value, period ("day" or "hour"), uniform (true if the rate applies uniformly over its stated window, or if daily), hours (required for hour rows; 24 if throughout the day, otherwise the explicitly stated number of applicable hours).
E: value, unit ("mWh", "Wh", "kWh", "J", or "kJ"), per (number of successful units covered by the lower bound; 1 if per job).
C: value, unit ("g" or "kg"), period ("day" or "hour"), uniform (true if 24 hourly allowances are assessed as a summed daily budget, or if daily).
G: low, high, unit ("g/kWh", "kg/kWh", or "g/MWh").
Return only a JSON array.
