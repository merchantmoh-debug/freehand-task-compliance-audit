# Attribution and licences

## This package

Original code in `scripts/` and `tests/` is released under the MIT License (`LICENSE`). Original text in `docs/`, `README.md` and `CHANGELOG.md`, and the synthetic outputs in `results/`, are released under Creative Commons Attribution 4.0 International (https://creativecommons.org/licenses/by/4.0/). Copyright 2026 Mohamad Al-Zawahreh.

## Third-party material, unmodified

`upstream/score_outputs.py`, `upstream/task_card_initial.json` and the licence files in `upstream/LICENSES/` come from the Agents' Last Exam repository, https://github.com/rdi-berkeley/agents-last-exam, at commit `4765b9f5f81b329eaabaa76aee14972499c0c50a` (5 June 2026). Attribution: UC Berkeley RDI and RDI Foundation. At that commit the repository licenses its software under Apache-2.0 (`upstream/LICENSES/LICENSE`) and its benchmark content, including `tasks/`, under CC BY 4.0 (`upstream/LICENSES/LICENSE-DATA`). No changes were made.

`upstream/hf_ff5_input/agent_prompt.md`, `manifest.json` and `README.md` come from the Hugging Face dataset `agents-last-exam/agents-last-exam-data`, path `tasks/business_finance/ff5_public_reconstruction/base/input/`, revision `e9a2674a62f7d8069f136e642c10e8d8e9979dbf`. The dataset is licensed CC BY 4.0. Attribution: UC Berkeley RDI and RDI Foundation. No changes were made. These are the agent-visible task inputs only; no evaluator references are included.

Inclusion of third-party material does not imply endorsement by its authors.

## Not included

The Freehand paper (Zeng et al., arXiv:2612.02442v1) is cited by its versioned URL and is not redistributed. ALE's gated evaluator references are not included, requested or used.
