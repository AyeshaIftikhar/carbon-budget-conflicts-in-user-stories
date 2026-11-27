# External reference audit

This is an independent automated-agent audit of the supplied case text, reference values, source mapping, and raw story snapshot. It is not human annotation. No predictions or dataset build script were inspected. Reference files were not changed.

## Findings

All 18 finite reference calculations match exact rational arithmetic under the assumption that a daily workflow unit denotes the image or image search counted by its energy bound. All six missing-information controls have the appropriate null fields. All 24 case source IDs match the family mappings. All six one-based source line numbers and SHA-256 hashes match the supplied raw snapshot, hashing each line without its line terminator.

A material unit ambiguity remains in all 18 finite cases. Clause 2 counts successful workflow units, while clause 3 charges energy per image or per image search. The cases never explicitly equate those units. The batch attachment, group download, and folder upload families make the ambiguity particularly salient. A workflow unit could mean a completed batch or folder operation with an unspecified number of images. Their exact energy minima and thresholds therefore require an additional unit definition. The supplied gold arithmetic is valid under the intended one-unit/one-image or one-unit/one-search interpretation, but the case wording does not uniquely establish that interpretation. Defining clause 2 directly in successfully staged images, attached images, image downloads, annotated images, image searches, or uploaded images would resolve this issue. No reference values were silently revised.

## Calculation method and endpoints

Normalize electricity to kWh and the daily cap to g CO2. Minimum daily electricity is daily count multiplied by electricity per counted unit. Threshold equals daily cap divided by minimum daily electricity, in g CO2/kWh. The tested grid interval is the closed interval [45, 247]. Conflict holds strictly above the threshold. A threshold below 45 produces always_conflict, a threshold from 45 inclusive to 247 exclusive produces conditional_conflict, and a threshold at or above 247 produces no_conflict. These labels concern compatibility with stated lower bounds, not a guarantee that every larger actual energy consumption meets the cap.

The case context explicitly holds candidate grid intensity constant for the modeled daily workload. CO2 appears consistently in both the cap and grid factor. The arithmetic uses the stated grid range. This audit did not independently validate the NESO snapshot or its claimed range because the raw grid data were outside the assigned inputs.

| Case | Daily count, interpreted unit | Stated energy floor | Minimum kWh/day | Cap g CO2/day | Threshold g CO2/kWh | Recomputed class |
|---|---:|---|---:|---:|---:|---|
| EXT01-1 | 1,000 | 0.4 Wh/image | 0.4 | 12 | 30 | always_conflict |
| EXT01-2 | 1,000 | 0.4 Wh/image | 0.4 | 32 | 80 | conditional_conflict |
| EXT01-3 | 1,000 | 0.4 Wh/image | 0.4 | 100 | 250 | no_conflict |
| EXT02-1 | 2,400 | 0.54 kJ/image | 0.36 | 14.4 | 40 | always_conflict |
| EXT02-2 | 2,400 | 0.54 kJ/image | 0.36 | 43.2 | 120 | conditional_conflict |
| EXT02-3 | 2,400 | 0.54 kJ/image | 0.36 | 88.92 | 247 | no_conflict |
| EXT03-1 | 5,000 | 80 mWh/image | 0.4 | 8 | 20 | always_conflict |
| EXT03-2 | 5,000 | 80 mWh/image | 0.4 | 60 | 150 | conditional_conflict |
| EXT03-3 | 5,000 | 80 mWh/image | 0.4 | 120 | 300 | no_conflict |
| EXT04-1 | 600 | 3.6 kJ/image | 0.6 | 26.4 | 44 | always_conflict |
| EXT04-2 | 600 | 3.6 kJ/image | 0.6 | 120 | 200 | conditional_conflict |
| EXT04-3 | 600 | 3.6 kJ/image | 0.6 | 210 | 350 | no_conflict |
| EXT05-1 | 12,000 | 0.1 kWh/1,000 searches | 1.2 | 0 | 0 | always_conflict |
| EXT05-2 | 12,000 | 0.1 kWh/1,000 searches | 1.2 | 54 | 45 | conditional_conflict |
| EXT05-3 | 12,000 | 0.1 kWh/1,000 searches | 1.2 | 480 | 400 | no_conflict |
| EXT06-1 | 800 | 0.144 kJ/image | 0.032 | 0.32 | 10 | always_conflict |
| EXT06-2 | 800 | 0.144 kJ/image | 0.032 | 5.76 | 180 | conditional_conflict |
| EXT06-3 | 800 | 0.144 kJ/image | 0.032 | 7.904 | 247 | no_conflict |

All 18 entries match their reference minimum_kwh_per_day, threshold, verdict, and evidence set {2, 3, 4, 5}, subject to the unit interpretation above. Equality at threshold is feasible at the energy floor. EXT05-2 therefore has one feasible grid endpoint at 45 and conflict at every greater grid intensity in the interval. EXT02-3 and EXT06-3 are feasible at the upper endpoint 247. EXT05-1 has a legitimate zero cap and threshold zero, with strictly positive grid factors throughout the tested interval.

## Missing-information controls

EXT01-0, EXT02-0, EXT03-0, EXT04-0, EXT05-0, EXT06-0 each omit a daily volume requirement, an energy lower bound per successful unit, and a carbon cap. Their story and grid range do not supply these missing constraints. Each reference correctly uses insufficient_information with null threshold, evidence, and minimum_kwh_per_day. The raw mapped public stories also contain none of these numeric requirements.

## Source mapping and paraphrase faithfulness

| Family | Source ID and one-based line | Hash | Faithfulness assessment |
|---|---|---|---|
| upload_staged_images | neurohub:11 | Matches | Preserves upload-before-attachment order and researcher role. Image restriction is a disclosed specialization. Laboratory record generalizes log book page. |
| attach_image_batch | neurohub:51 | Matches | Preserves multiple-file attachment to one record and user role. Image restriction is disclosed. Batch preserves the at-once intent. |
| download_image_batch | neurohub:52 | Matches | Preserves group download from search results and user role. Image restriction is disclosed. Group download implies the original in-one-go behavior, though simultaneity could be stated more explicitly. |
| annotate_physiology | neurohub:79 | Matches | Preserves physiology images, standard metadata, and researcher role. Omits the original downstream search and comprehension rationale, without adding a conflicting requirement. |
| search_cell_images | neurohub:82 | Matches | Preserves cell-image search using metadata and researcher role. The paraphrase drops the explicit standard-metadata qualifier. This is a small loss of specificity that should be retained if exact functional fidelity matters. |
| bulk_image_upload | neurohub:93 | Matches | Preserves bulk upload, directories, minimal effort, and researcher role. Image restriction is disclosed. Standalone files become less explicit in image folders, which narrows the original scope. |

All four variants in each family repeat the mapped paraphrase exactly and use the same source ID. Image-only specializations and constructed numeric criteria are disclosed in provenance. The scenarios are source-grounded workflow adaptations with constructed numeric requirements. This audit establishes internal mapping consistency with the provided raw source snapshot. It does not establish independent remote retrieval, bibliographic equivalence of the listed Zenodo and DOI records, measured deployment characteristics, or independent human reference labeling.


## Final amended audit after explicit operation-unit definition

The regenerated final case text was independently reread after the workload wording was amended. The original findings above remain visible as the audit history. The material workflow-unit ambiguity identified there is resolved for the reported final trial. Each of the 18 finite cases now explicitly defines one counted successful image operation as exactly one successfully staged image, attached image, image download, annotated image, image search, or uploaded image, matching the denominator of its energy bound. The image search family explicitly counts searches, and its energy bound remains per 1,000 such searches. The batch and folder story context therefore introduces no remaining ambiguity in the workload count.

Exact rational arithmetic was rerun from the regenerated text for all 18 finite cases. All reference electricity minima, cap-derived thresholds, verdicts on the closed [45, 247] interval, and evidence sets {2, 3, 4, 5} match. All six missing-information controls retain the correct insufficient_information verdict and null numeric and evidence fields. All 24 source IDs and story strings still match the family mapping. The explicit constant-intensity daily modeling context remains present. No residual unit or classification ambiguity was identified in these final inputs.

The minor paraphrase specificity observations and provenance verification limits recorded above still apply. They do not change the finite numerical answers. No predictions or build script were accessed, no reference data were altered by this audit, and this remains an automated-agent review without a claim of human annotation.

Final audited cases SHA-256: `383c9b730bf4394d7fae721c90faf26220eed8ee2a09f92a992f0f93677633fe`.

Reference SHA-256 at amended audit: `c1dafdd2cb2030b5c99a4000865909ecc8596d5f3232b97f0af9217293f9fcda`.
