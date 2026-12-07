# Freehand / Agents' Last Exam: an independent task-compliance audit

**Research note and reproducibility package, v0.2.1, 2026-12-07.** Author: Mohamad Al-Zawahreh. Independent and not peer reviewed. This is not an official benchmark correction.

Archived on Zenodo: https://doi.org/10.5281/zenodo.24930647 (all versions; v0.2.0 is https://doi.org/10.5281/zenodo.24930648). Questions to the maintainers: microsoft/FreeHand#270 and rdi-berkeley/agents-last-exam#144.

## Main result

Section 5.4 of the Freehand preprint (arXiv:2612.02442v1) reports that on the Agents' Last Exam (ALE) task `ff5_public_reconstruction`, Freehand "autonomously pivots to SEC filings and Kenneth French archives" and scores a mean of 0.96 over three runs, while Codex stops to request the paper it was told to read.

Three facts are established here:

1. **The task forbids that source by name.** The agent-visible prompt says "Do not use … Ken French's data library" and "Do not use any precomputed Fama-French factor package, file, or API". The prompt, manifest and readme are byte-identical at all 400 public revisions of the ALE input data that contain them (29 May to 22 October 2026). The files are vendored in `upstream/hf_ff5_input/` and checked by `scripts/verify_inputs.py`.
2. **The scorer cannot tell a missing trace from a clean one.** With the unmodified ALE scorer and fabricated data, the same perfect CSV scores 1.00 when no access trace is supplied and 0.00 when the trace records the Dartmouth host. All 11 synthetic checks reproduce.
3. **The paper describes the runs two ways.** Appendix F calls the same runs "reconstruction from primary public filings".

What is not established: whether the three runs actually used the French data library. No run records are public. If Section 5.4 is accurate, the runs breached a hard constraint of the task. Rescoring them to zero would lower Freehand's reported ALE mean by 0.91 points and, by our approximation, move its advantage over Codex from p = 0.045 to roughly p = 0.08–0.12. The authors can settle the question from their access records. Details and limits are in the [audit report](docs/audit_report.md).

## Replay

Python 3.11 to 3.13 (tested on 3.11.9 and 3.13.5), with the versions pinned in `requirements.txt`. From this directory:

```sh
python -m venv .venv
# activate the environment with your shell's usual command
python -m pip install -r requirements.txt
python scripts/verify_manifest.py
python scripts/verify_inputs.py
python scripts/reproduce.py --output my_receipt.json
python scripts/sensitivity.py
python -m unittest discover -s tests -v
```

Everything above runs offline after installing dependencies. `reproduce.py` checks the upstream Git blob identities before running and exits non-zero if any check fails. `--output` writes a new file and never overwrites one. `scripts/fetch_sources.py` is an optional, network-enabled way to re-download every pinned source and check its Git blob; see `docs/source_preservation.md`.

## Contents

- [Audit report](docs/audit_report.md): evidence, mechanism, reproduction, conditional effect, limits.
- [Other case studies](docs/case_audit.md): screen of the paper's other named success cases; leads only.
- [Claim ledger](docs/claim_ledger.csv): each claim, its status, its evidence and what would overturn it.
- [Source registry](docs/sources.json): pinned identities of every source used.
- [Public evidence requests](docs/public_evidence_requests.md): the questions put to the Freehand and ALE maintainers.
- `results/`: the original reproduction receipt, an independent replay, the input-revision history, and the conditional arithmetic. Earlier receipts are kept unchanged; new results are added as new files.
- `upstream/`: unmodified third-party files with their licences. See `NOTICE.md`.

## Scope

This package measures one thing: whether the task's numerical reward can certify that its source rules were followed. It does not claim that the Freehand study as a whole is invalid, that minimal harnesses are inferior, or that anyone acted improperly. Corrections, including any that resolve the concern in the authors' favour, will be published as new versions.
