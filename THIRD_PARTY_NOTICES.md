# Third-party material

The authors' own code is licensed under [MIT](LICENSE), and their data and documentation under [CC BY 4.0](LICENSE-DATA). Those licences do not extend to the third-party material below, which keeps its own terms. The terms were checked against the publishers' pages on 26 December 2026.

## NeuroHub user stories

- **Source:** Fabiano Dalpiaz, *Requirements data sets (user stories)*, version 1, 2018. DOI [10.17632/7zbk8zsd8y.1](https://doi.org/10.17632/7zbk8zsd8y.1). File `g18-neurohub.txt`, retrieved from the [Zenodo record](https://zenodo.org/records/13880060).
- **Terms:** The Zenodo record lists CC BY 4.0. Its description also says that the curator is "not aware of license agreements or intellectual property rights on the requirements / user stories". The rights in the original stories are therefore uncertain.
- **What is included here:** Paraphrases of six stories, with source line numbers and line hashes, in `provenance/story_mapping.json` and the extension scenarios. The two paste files in `added_analysis/rerun/` repeat the scenario text. The original file is not redistributed. `fetch_sources.py` downloads it from the publisher.
- **Changes made:** Stories were paraphrased and, where needed, restricted to image files. All numerical criteria were added for this study.

## Great Britain grid carbon intensity

- **Source:** National Energy System Operator (NESO), [Carbon Intensity API](https://api.carbonintensity.org.uk), Great Britain. [API documentation](https://carbon-intensity.github.io/api-definitions/).
- **Terms:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **What is included here:** The API response in `provenance/neso.json`, unmodified.
- **Changes made:** `data/external/grid_snapshot.json` is filtered to the 336 half-hour periods from 1 October 2026 00:00 UTC to 8 October 2026 00:00 UTC, with a summary added. `added_analysis/scripts/daily_intensity.csv` and `added_analysis/figures/figure2_daily_intensity.png` show daily values calculated from it.
