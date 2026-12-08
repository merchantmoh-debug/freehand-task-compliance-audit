# Numerical reward is not task compliance

An independent audit of the FF5 case in Microsoft Research's *Freehand: The Bitter Lesson Comes to Agent Harnesses*.

**Mohamad Al-Zawahreh · 7 December 2026 · v0.3.0 review candidate.** The archived [v0.2.0 release](https://github.com/merchantmoh-debug/freehand-task-compliance-audit/releases/tag/v0.2.0) has DOI [10.5281/zenodo.24930648](https://doi.org/10.5281/zenodo.24930648). The Zenodo concept DOI is [10.5281/zenodo.24930647](https://doi.org/10.5281/zenodo.24930647). This branch contains subsequent review corrections; it is not yet a new archived release.

## Update — 7 December 2026: Authors' response

The Freehand authors acknowledged that the reference to Kenneth French archives in Section 5.4 was a drafting error and committed to correcting it in the next preprint revision. They report an internal audit of all three FF5 execution traces (262 bash calls), with no unauthorized source access or use of precomputed factor data. They also confirmed that `FF5_OBSERVABLE_TRACE_PATHS` was not set during official automated scoring. The reported scores remain unchanged according to the authors.

The underlying traces have not been made available to this audit, so source compliance remains author-reported rather than independently verified. This update does not allege a source violation or establish a need to revise the reported scores. The reproduced evaluator limitation remains unaffected: numerical reward alone does not establish source compliance. The historical findings and conditional sensitivity analysis below are retained for transparency, not as a claim that the conditional score adjustments are warranted.

## Finding

[Section 5.4 of Freehand v1](https://arxiv.org/html/2612.02442v1#S5.SS4) reports a mean score of 0.96 across three attempts at Agents' Last Exam's financial factor reconstruction task, against 0.00 for Codex. It attributes the result in part to Kenneth French archives. The [agent-visible task instructions](upstream/hf_ff5_input/agent_prompt.md) expressly prohibit Ken French's data library and precomputed Fama-French factor data. Finding permitted raw data is part of the task.

The question is whether the reported score establishes that the task was completed under those rules. It does not. Using the [unmodified public scorer](upstream/score_outputs.py) and the **same fabricated, numerically perfect CSV** in every condition, we reproduced:

| Evidence supplied to scorer | Numerical score |
|---|---:|
| Allowed SEC URL | 1.00 |
| Disallowed Dartmouth URL | 0.00 |
| No trace | 1.00 |

All 11 synthetic checks pass. The published scorer intentionally uses a best-effort source check, conditional on the availability of traces. The experiment shows that a score alone cannot distinguish verified compliance from missing evidence; it does not reproduce the original model runs.

## Why the reported result warrants review

The audit preserves the three task input files and a recorded history of 400 public data revisions containing them, with identical Git blob identities. Appendix F describes the runs more generally as reconstruction from public filings; neither description independently establishes which data the agents actually used.

If the reported Freehand runs used prohibited data under the preserved task rules, their compliance must be reassessed. Setting all three FF5 scores to zero, holding every other score fixed, would reduce the reported Astra ALE mean by approximately **0.91 percentage points**: about 23% of the published Freehand–Codex gap and nearly all of the published Freehand–Pi gap. The corrected ranking against Pi and the exact corrected statistical test cannot be established from rounded aggregates alone. See the [conditional analysis](docs/audit_report.md#5-conditional-effect-on-the-reported-comparison) and [exact sign-flip relation](docs/signflip_sensitivity.md).

The unresolved historical question can be answered by the original instructions, evaluation contracts, independent access records and per-task scores. Requests are public: [Freehand #270](https://github.com/microsoft/FreeHand/issues/270) and [ALE #144](https://github.com/rdi-berkeley/agents-last-exam/issues/144).

## Reproduce the finding

Python 3.11–3.13; use the pinned dependencies. From this directory:

```sh
python -m venv .venv
# Activate the environment for your operating system.
python -m pip install -r requirements.txt
python scripts/verify_manifest.py
python scripts/verify_inputs.py
python scripts/reproduce.py --output my_receipt.json
python -m unittest discover -s tests -v
```

The replay is offline after dependencies are installed, uses no real financial values, and requires neither a model nor hidden benchmark references. The input verifier checks the vendored bytes and the consistency of the recorded history; it is not a fresh query of every upstream revision. The historical arithmetic and approximation can be replayed using `python scripts/sensitivity.py`; the approximation is superseded by the exact relation in the current review.

## Evidence and scope

- [Full audit report](docs/audit_report.md) — findings, sources, methods and conditional effects.
- [Statistical sensitivity note](docs/signflip_sensitivity.md) — exact relationship for the paper's paired sign-flip test.
- [Other case studies](docs/case_audit.md) — preliminary source screen, not additional confirmed violations.
- [Claim ledger](docs/claim_ledger.csv) and [source registry](docs/sources.json) — claims and provenance.
- [Public evidence requests](docs/public_evidence_requests.md) and [source preservation](docs/source_preservation.md).

This audit does not establish that Freehand's original runs violated the task, that the whole study is invalid, or that minimal harnesses are inferior. It establishes a measurement limitation and identifies a specific historical question whose answer matters to the interpretation of the reported result. Code and materials are licensed as described in [NOTICE.md](NOTICE.md).
