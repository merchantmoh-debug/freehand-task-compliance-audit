# Changelog

## 0.3.0, 2026-12-07 (review candidate; not yet archived)

- Reworked the public entry point to lead with the reproduced scorer result and link directly to evidence.
- Distinguished the paper's different source descriptions from a demonstrated historical violation, and recorded the precise limits of the offline revision survey.
- Superseded the earlier normal-approximation p-values with a proved conditional sign-flip relationship and exact finite tests. The conditional mean reduction is unchanged; no original run was rescored.
- Clarified independent source and content-provenance enforcement in the proposed follow-up.
- Preserved v0.2.0 and its Zenodo archive; the new version requires a separate release and archive.
- Recorded the Freehand authors' response of 7 December 2026 in `README.md`, the report header and the claim ledger (C09 status, new C17). Rebuilt `MANIFEST.sha256`, which no longer matched the README after that update.

## 0.2.1, 2026-12-07 (metadata only)

- Added the Zenodo DOIs (all versions 10.5281/zenodo.24930647; v0.2.0 10.5281/zenodo.24930648) to `README.md` and `CITATION.cff`.
- Recorded that the two evidence requests were posted, as microsoft/FreeHand#270 and rdi-berkeley/agents-last-exam#144.
- No change to code, data, results or findings. The v0.2.0 tag and its Zenodo archive are unchanged.

## 0.2.0, 2026-12-07 (first public release candidate)

- Added the agent-visible FF5 task inputs from the ALE Hugging Face dataset and a record of their Git blob identity at every dataset commit. The prompt forbids Ken French's data library and precomputed factor files by name, and is identical at all 400 commits that contain it (29 May to 22 October 2026). This replaces an earlier, unverified note about such a ban.
- Read the Freehand v1 PDF directly. Recorded the difference between Section 5.4 ("SEC filings and Kenneth French archives") and Appendix F ("primary public filings").
- Added `scripts/verify_inputs.py` and `tests/test_inputs.py`.
- Extended `scripts/sensitivity.py` with a per-round check and an approximate effect on the paper's Freehand-vs-Codex ALE test. New output: `results/conditional_sensitivity_v0.2.json`.
- Added an independent replay receipt on Python 3.11.9 (`results/scorer_reproduction_replay_py3119.json`); identical to the original receipt apart from the Python version.
- Confirmed the historical licences of the vendored ALE files (Apache-2.0 software, CC BY 4.0 task content) and vendored the licence texts.
- `fetch_sources.py` now verifies the Hugging Face input files against their known blobs.
- Cited related public reports: ALE pull request #93, ALE issue #114, ALE pull request #48, Freehand issue #203.

## 0.1.0, 2026-12-07 (unpublished draft)

Internal draft. Its original receipts (`results/scorer_reproduction.json`, `results/conditional_sensitivity.json`, `results/test_log.txt`) are kept unchanged.
