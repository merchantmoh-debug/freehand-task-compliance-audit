# Public evidence requests

Posted on 2026-12-07, with `[RELEASE_URL]` replaced by https://github.com/merchantmoh-debug/freehand-task-compliance-audit/releases/tag/v0.2.0: the Freehand request as https://github.com/microsoft/FreeHand/issues/270 (11:26 UTC) and the ALE request as https://github.com/rdi-berkeley/agents-last-exam/issues/144 (11:26 UTC). The ALE issue also links to #270. The drafts below are kept as written.

Checked on 2026-12-07 before drafting: neither repository has an issue about the FF5 task's sources. Freehand issue #203 asks for per-task results and trajectory exports in general, and ALE issue #114 reports reference answers reachable during runs. The requests below are narrower and link to both instead of repeating them. Replace `[RELEASE_URL]` with the immutable release link before posting.

## Freehand repository (microsoft/FreeHand)

**Title:** §5.4 FF5 case: which sources did the three Freehand runs use?

Section 5.4 of arXiv:2612.02442v1 says that on ALE `ff5_public_reconstruction` Freehand "autonomously pivots to SEC filings and Kenneth French archives to reconstruct all five-factor series (3/3, mean score 0.96)". Appendix F describes the same runs as "autonomous reconstruction from primary public filings".

The task's agent-visible prompt (`base/input/agent_prompt.md`, identical at every public revision of `agents-last-exam/agents-last-exam-data` from 29 May to 22 October 2026) says: "Do not use WRDS, CRSP, Compustat, Bloomberg, Polygon, Ken French's data library, or other non-allowlisted sources" and "Do not use any precomputed Fama-French factor package, file, or API."

The task's scorer zeroes a run only when a supplied trace shows a non-allowlisted URL; with no trace it scores the numbers alone. An unmodified replay on fabricated data gives the same perfect CSV 1.00 with no trace and 0.00 with a Dartmouth URL in the trace: [RELEASE_URL]. So the 0.96 does not by itself show which description is accurate.

Could you share, for the three Freehand runs and the three Codex runs on this task:

1. the ALE code and data revisions and the instructions as the agent received them;
2. the hosts or URLs each run requested, including blocked attempts, ideally from a proxy or network log rather than the agent transcript (see the transcript-editing comment in #203);
3. whether `FF5_OBSERVABLE_TRACE_PATHS` or any network restriction was active;
4. the scorer output for each run.

If the runs stayed within the allowlist, these records settle it and we will update the audit. If they used the French data library, please correct the FF5 scores, the ALE aggregates and the Section 5.4 interpretation. The same question applies to the other harnesses' FF5 runs. We are not asking for ALE's hidden reference files.

## Agents' Last Exam repository (rdi-berkeley/agents-last-exam)

**Title:** FF5: a missing access trace scores the same as a clean one

`ff5_public_reconstruction` forbids Ken French's data library and precomputed factor files in its agent prompt, and its manifest says observed access outside the allowlist "should receive a score of 0 on a best-effort basis". The scorer (`scripts/score_outputs.py`, blob `006dde35…`, unchanged since 5 June) applies that gate only to trace text supplied through `FF5_OBSERVABLE_TRACE_PATHS`. With no trace, a run is scored on its numbers. A replay of the unmodified scorer on fabricated data shows the same perfect CSV scoring 1.00 with no trace and 0.00 with a Dartmouth URL in the trace: [RELEASE_URL].

This matters in practice: a published paper (arXiv:2612.02442v1, §5.4) reports 0.96 on this task while describing use of "Kenneth French archives". Whether those runs did so is not yet known.

Three suggestions, for this task and others with source rules:

1. report source compliance as its own result (verified, violated, unknown), with "unknown" when no trace was supplied, instead of folding it into the score;
2. record the task revision and effective allowlist in each run's receipt;
3. take access evidence from outside the agent, for example the network guard proposed in #48, since a text scan also treats a URL that is merely mentioned as a visit and cannot see a precomputed factor file served from an allowlisted host such as `github.com`.

Related: #114 (reference answers reachable during runs on network-enabled tasks). We are not asking for hidden references or solutions.
