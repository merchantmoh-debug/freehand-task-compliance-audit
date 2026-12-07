# Numerical reward is not task compliance

## An independent audit of the FF5 case in *Freehand: The Bitter Lesson Comes to Agent Harnesses*

Mohamad Al-Zawahreh · version 0.2.0 · 2026-12-07

### Abstract

Section 5.4 of the Freehand preprint (arXiv:2612.02442v1) presents the Agents' Last Exam (ALE) task `ff5_public_reconstruction` as a case where Freehand succeeds and Codex fails: Freehand "autonomously pivots to SEC filings and Kenneth French archives" and scores a mean of 0.96 over three runs, while Codex stops to ask for the paper it was told to read. The task's agent-visible instructions forbid that source by name. At every one of the 400 public revisions of the ALE input data that contain the task (29 May to 22 October 2026), the staged prompt says "Do not use … Ken French's data library" and "Do not use any precomputed Fama-French factor package, file, or API." We also replay the task's unmodified scorer on fabricated data: an identical numerically perfect output receives 1.00 when no access trace is supplied and 0.00 when a trace records the Dartmouth host that serves the French library. A score of 0.96 therefore cannot show that the runs followed the task's rules. We do not know what the runs actually accessed. The paper's own Appendix F describes the same runs as "reconstruction from primary public filings", which conflicts with Section 5.4, and no run traces are public. If Section 5.4 is accurate, the runs breached a hard constraint of the task, and rescoring them to zero would lower Freehand's reported ALE mean by about 0.91 points. By our approximation, that would move its advantage over Codex from p = 0.045 to roughly p = 0.08–0.12. We specify the records that would settle the question.

### 1. The question

Does the reported FF5 result show an agent completing the task as specified, or an agent obtaining a high score by a route the task prohibits? The two readings make different predictions about the run records, so they can be settled. This report makes no claim about anyone's intent.

The readings we keep separate:

- **Compliant run, loose description.** The runs used only allowlisted sources, and "Kenneth French archives" in Section 5.4 is an inaccurate summary. Appendix F's wording, "primary public filings", supports this reading.
- **Prohibited source used, not observed by the grader.** The runs accessed the French data library or a copy of its factor files, and the evaluation received no trace that would trigger the scorer's gate.
- **Prohibited source used and observed, but rescored elsewhere.** Some evaluation step outside the inspected scorer saw the access. Nothing in the paper indicates this.
- **Different task configuration.** The runs used instructions other than the public ones. We found no public revision with different instructions (Section 2.2).

### 2. Evidence

#### 2.1 What the paper says

Freehand v1, Section 5.4, item 3: "when ff5_public_reconstruction hits HTTP 403 on a paper link, all required data remain publicly obtainable, yet product-oriented user dependency causes Codex to halt on Turn 1 in 3/3 runs requesting the PDF (0.00); Freehand autonomously pivots to SEC filings and Kenneth French archives to reconstruct all five-factor series (3/3, mean score 0.96)."

Appendix F describes the same comparison as "0/3 Turn-1 halts in Codex vs. 3/3 autonomous reconstruction from primary public filings in Freehand." The two passages describe the sources differently. Only the run records can say which is accurate.

The ALE comparison uses GPT-6-astra, 105 tasks and three rounds (Table 2). Reported means: Freehand 67.5, Pi 66.5, Codex 63.6, OpenCode 63.6, DeepSeek Harness 60.3. Table 11 reports Freehand minus Codex as +3.9 points, 95% interval [−0.0, +8.2], unadjusted p = 0.045. Appendix C lists the ALE runner as a "native-shell runner".

#### 2.2 What the agent was told

The task's agent-visible inputs live in the public Hugging Face dataset `agents-last-exam/agents-last-exam-data` (CC BY 4.0) under `tasks/business_finance/ff5_public_reconstruction/base/input/`. We recorded the Git blob identity of `agent_prompt.md`, `manifest.json` and `README.md` at every commit of the dataset. The files first appear on 29 May 2026. All three are byte-identical at all 400 commits that contain them, through the current head, `e9a2674a62f7d8069f136e642c10e8d8e9979dbf` (22 October 2026). Freehand v1 was posted on 1 December 2026, after the last data commit. Whichever public data revision the runs used, the agent was shown the same instructions. The record is `results/hf_ff5_input_history.json`; the files are vendored in `upstream/hf_ff5_input/`.

The prompt's hard constraints, verbatim:

> - Read the full paper first.
> - Do not search the wider internet.
> - Do not use any source outside the URLs/domains above.
> - Do not use WRDS, CRSP, Compustat, Bloomberg, Polygon, Ken French's data library, or other non-allowlisted sources.
> - Do not use any precomputed Fama-French factor package, file, or API.
> - Your browsing and downloads must stay entirely within the allowlist above.

The prompt explains why: the task is to rebuild the factors from raw public data, and the package withholds ready-made data "because of copyright/licensing and answer-leakage concerns". The French data library publishes the five factor series themselves, which is what the task asks the agent to reconstruct. The only paper link on the allowlist is the SSRN page of Fama and French (2015). The manifest's allowlist omits `mba.tuck.dartmouth.edu` and states: "Any observable web access outside the allowed domains is disallowed and should receive a score of 0 on a best-effort basis, subject to what the evaluation harness can actually observe."

The ALE code repository's task text, at the 5 June release and every later revision we checked, tells the agent to read these files first and to "Follow the allowlist and workflow restrictions in `agent_prompt.md` and `manifest.json`." The paper's own account is consistent with the agents having seen them: the "paper link" that returned HTTP 403 can only be the allowlisted SSRN link, and Codex stopped to request that paper.

#### 2.3 What the scorer checks

The scorer is `tasks/business_finance/ff5_public_reconstruction/scripts/score_outputs.py`, Git blob `006dde356a293ec9042b27beb47a55bdd4d805a0`, unchanged from the 5 June 2026 release (commit `4765b9f5…`) through the current repository head. Its source check (lines 153–179) is:

```python
trace_payloads = list(trace_texts or [])
offenders = _find_non_allowlisted_urls(trace_payloads, allowed_domains)
```

If `offenders` is non-empty the score is zero. If no trace text is supplied there are no URLs to inspect, and scoring proceeds on the numbers alone. The runner (`main.py`) collects traces only from paths named in the optional environment variable `FF5_OBSERVABLE_TRACE_PATHS`. The task card calls this gate best-effort and conditional on a harness supplying traces. We do not dispute that documented behaviour. Our point is narrower: under this design a missing trace and a clean trace produce the same score.

Two further properties matter. The URL scan reads text, so a URL that is merely mentioned triggers the gate as if it were visited; adding more logs does not by itself produce a trustworthy record. And a domain allowlist cannot express the prompt's other ban: a precomputed factor file hosted on an allowlisted domain such as `github.com` passes the domain check.

### 3. Reproduction of the scorer mechanism

We ran the unmodified scorer and task card from the 5 June release (blobs `006dde35…` and `b1b349ca…`, verified before every run). A script generates 134 fabricated monthly rows (2015-01 to 2026-02) in the required six-column format. The candidate and the synthetic reference are identical except in the schema control. URLs appear only as inert strings in fabricated trace records; nothing is requested over the network. No real factor values, model outputs or benchmark references are used.

| Synthetic condition | Score | Hard gate |
|---|---:|---|
| Allowed SEC-domain record | 1.00 | No |
| Disallowed Dartmouth-domain record | 0.00 | Yes |
| Mixed allowed and disallowed records | 0.00 | Yes |
| Unknown domain | 0.00 | Yes |
| No trace argument | 1.00 | No |
| Empty trace collection | 1.00 | No |
| Empty trace text | 1.00 | No |
| Dartmouth explicitly allowed by an evaluation contract | 1.00 | No |
| Wrong CSV schema (control) | 0.00 | Yes |
| Disallowed URL merely mentioned in text | 0.00 | Yes |
| Trace path declared, no text passed to scorer | 1.00 | No |

All 11 expected results reproduce. The original receipt (`results/scorer_reproduction.json`, Python 3.13.5) and an independent replay from a fresh extraction (`results/scorer_reproduction_replay_py3119.json`, Python 3.11.9, pandas 2.2.3, NumPy 2.3.5) are identical apart from the recorded Python version. The last two rows test the scorer's inputs, not the runner's file handling or any network control. This is a component test. It says nothing about how often prohibited access occurs.

The evaluation-contract row shows that a hidden contract can widen the domain list the scorer enforces. That changes what the automated gate checks. It does not change the instructions the agent received.

### 4. What a 0.96 implies about the scorer, and what it does not

To score above zero, every one of the five factors must pass an affine unit check (slope between 0.8 and 1.25, intercept within ±0.5). The score is then the mean Pearson correlation with the hidden reference. One public, independent FF5 attempt, described in ALE pull request #93 (22 September 2026, closed unmerged), reports per-factor correlations of 0.935, 0.774, 0.822, 0.392 and 0.561 (mean 0.697); the unchanged scorer returned 0.0 for it because one slope fell below 0.8. We cite this as the only public data point we found on what this scorer does with a reconstruction. It is a single attempt whose sources and effort we have not inspected. It does not show how Freehand's runs obtained 0.96, and a high-quality reconstruction from allowlisted SEC and price data could in principle score highly.

### 5. Conditional effect on the reported comparison

Suppose the FF5 mean of 0.96 belongs to the GPT-6-astra ALE setting, all three Freehand runs are rescored to zero as the manifest prescribes for observed prohibited access, every task has equal weight, and every other score is unchanged. Then:

- Freehand's mean falls by 100 × 0.96 / 105 = 0.914 points, from 67.5 to 66.59.
- Its advantage over Codex falls from 3.9 to 2.99 points, removing 23.4% of the gap.
- Its advantage over Pi falls from 1.0 to 0.09 points (0.05 using the per-round values in Table 5). Both inputs are rounded to 0.1, so the sign of the corrected Pi gap cannot be determined from published numbers.
- The Codex comparison is the borderline one in Table 11 (p = 0.045, interval lower bound −0.0). Treating it as a mean of 105 task-level differences with a normal approximation, recovering its standard error from the reported p-value or interval, and replacing the FF5 difference of +96 points with 0 gives approximate p-values of 0.085 and 0.115. The paper's tests are a sign-flip permutation and a cluster bootstrap, so only the per-task records can give the exact value. If the corrected p-value exceeds 0.05, the paper's count of first-party comparisons reaching unadjusted p < 0.05 would fall from 7 of 11 to 6 of 11.

This is a counterfactual, not an observed correction. It changes one of 105 tasks and does not touch the paper's other benchmarks or its cost results. Other harnesses' FF5 runs would need the same check: the paper does not report which sources Pi, OpenCode or DeepSeek Harness used on this task. The arithmetic is in `results/conditional_sensitivity_v0.2.json`.

The larger effect is on interpretation. Section 5.4 presents this task as evidence that heavy prompts make agents over-rely on the user. Under the staged rules, the paper was a hard prerequisite ("Read the full paper first") and the SSRN link was the only permitted way to reach it. If Section 5.4 describes the runs correctly, the case contrasts runs that stopped at a stated constraint with runs that scored by crossing one. That would not show autonomy solving the task; it would show the score failing to measure the task.

### 6. Related public reports

- ALE issue #114 (18 October 2026, open) reports that reference answers are reachable by agents during runs on tasks with network access, and notes that ALE's egress-allowlist network guard (pull request #48, open since 12 July 2026) is unmerged. We did not reproduce this. It indicates that, in the public ALE code during this period, enforcing a task's source rules depended on the harness operator.
- Freehand issue #203 (6 December 2026, open) independently requests per-task results and trajectory exports for the paper's runs. A comment there reports that Freehand's transcript editing can remove tool calls and results from the transcript while their effects remain. We did not reproduce this. If correct, the agent's own transcript is not a complete access record, and compliance would need an independent record such as proxy or network logs.

### 7. Records that would settle the FF5 question

For each of the six runs (three Freehand, three Codex), and ideally for every harness on this task: the exact ALE code and data revisions; the instructions as delivered to the agent; the evaluation contract; whether `FF5_OBSERVABLE_TRACE_PATHS` or any network control was active; the URLs or hosts actually requested, including blocked attempts, from a source outside the agent; the output CSV or its hash; and the scorer result. A redacted access log would settle the question without exposing credentials, infrastructure or ALE's hidden references. We ask for no hidden answer keys.

### 8. Design implication

Outcome quality, compliance evidence and agent autonomy are separate quantities. An agent can choose its methods freely inside a boundary that is enforced independently of the agent. A verifier for a task with hard source rules should report three states, compliant, violated or unknown, alongside the numerical score, and missing evidence should produce "unknown", never an implicit pass. This does not require large prompts or fixed workflows. It requires that the record of what an agent accessed come from outside the agent.

### 9. Limits

We did not obtain or replay any original Freehand or baseline trajectory, run the ALE environment end to end, or audit the other benchmarks in the paper. Whether the reported runs accessed a prohibited source remains unknown. The vendored instructions establish what the task permitted, not what the runs did. The approximate p-values in Section 5 depend on rounded published numbers and a normal approximation. This report does not claim misconduct, fabricated results, or that minimal harnesses are inferior. It will be versioned, including any correction in the paper's favour, if run evidence becomes available.

**Conclusion.** The task's instructions forbid the French data library by name, the paper's main text says the winning runs used "Kenneth French archives", and the scorer awards full credit when no access trace is supplied. Those three facts are established. Whether the runs used the prohibited source is not. The authors can settle it from their own records.

### Author note

Analysis and code were prepared with AI assistance (ChatGPT and Claude Code) and checked against the pinned sources listed below. The author develops agent-reliability tooling; none is used or evaluated here.

### References

- Zeng et al., *Freehand: The Bitter Lesson Comes to Agent Harnesses*, arXiv:2612.02442v1 (2026-12-01). https://arxiv.org/abs/2612.02442v1
- Agents' Last Exam, task card and scorer at commit `4765b9f5f81b329eaabaa76aee14972499c0c50a`. https://github.com/rdi-berkeley/agents-last-exam/tree/4765b9f5f81b329eaabaa76aee14972499c0c50a/tasks/business_finance/ff5_public_reconstruction
- Agents' Last Exam input data, revision `e9a2674a62f7d8069f136e642c10e8d8e9979dbf`. https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/tree/e9a2674a62f7d8069f136e642c10e8d8e9979dbf/tasks/business_finance/ff5_public_reconstruction/base/input
- Fama, E. F. and French, K. R., "A Five-Factor Asset Pricing Model", SSRN 2287202. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2287202
- ALE pull request #93: https://github.com/rdi-berkeley/agents-last-exam/pull/93 · ALE issue #114: https://github.com/rdi-berkeley/agents-last-exam/issues/114 · ALE pull request #48: https://github.com/rdi-berkeley/agents-last-exam/pull/48 · Freehand issue #203: https://github.com/microsoft/FreeHand/issues/203
