# Release checklist

For the authors. Steps for publishing v1.0.0 and adding its DOI.

## Decide or supply first

- [x] **Affiliation wording.** `CITATION.cff` names the School of Systems and Technology; the manuscript gives only the university. ORCIDs are optional.
- [x] **Licence approval.** The repository uses MIT for code (`LICENSE`) and CC BY 4.0 for data and documentation (`LICENSE-DATA`). Confirm that all three authors agree, and check any university or funder rules. State both licences on the Zenodo record.
- [x] **Public repository URL:** <https://github.com/AyeshaIftikhar/carbon-budget-conflicts-in-user-stories>
- [x] **Manuscript version** for `RELEASE_NOTES.md`.


## Publish and archive with Zenodo

Zenodo can archive a GitHub release automatically:

1. Complete the items above and commit the changes, including `added_analysis/` and `external_direct_prompt_rerun.md`. The manifest lists these files, so the integrity check fails without them.
2. Push the finished files to the public GitHub repository.
3. Sign in to [Zenodo](https://zenodo.org) with GitHub and switch the repository on in Zenodo's GitHub settings. Do this **before** creating the release, because earlier releases are not archived.
4. Set `date-released` in `CITATION.cff`, and remove the "not yet released" status from `RELEASE_NOTES.md`.
5. Update the hashes of the changed files in `package_manifest.json`, then repeat steps 1 to 3 of the [reproduction guide](reproduction.md).
6. Create a GitHub release tagged `v1.0.0`, using `RELEASE_NOTES.md` as its description.
7. Open the new Zenodo record and check its title, authors, licence, and files.

To know the DOI before publishing, use a manual Zenodo upload instead. Reserve a DOI in the upload form, add it to `CITATION.cff`, and upload the finished archive. Use one route only, or the release will have two DOIs.

## Add the DOI

Zenodo issues two DOIs: one for this version and one that covers all versions. Use the **version DOI** in the manuscript, because it points to the exact files used.

1. Add the DOI to `CITATION.cff`:

   ```yaml
   doi: "[version DOI]"
   ```

2. Update the citation section of `README.md`, and refresh the manifest hashes again.
3. Add the repository and DOI links to the manuscript statement below.

With the GitHub route, the DOI is issued after the release, so it appears in the repository but not inside the archived v1.0.0 files. This is normal. Do not move the `v1.0.0` tag to include it.

## Data and Code Availability statement

Keep the DOI placeholder until Zenodo issues the DOI:

> The prototype source code, 64 evaluation scenarios, reference labels, saved model outputs, repeated runs, and reproduction instructions are available at https://github.com/AyeshaIftikhar/carbon-budget-conflicts-in-user-stories. The version accompanying this manuscript is archived at [DOI URL]. Source-derived scenarios include provenance information identifying the original datasets and the assumptions introduced for this study.
