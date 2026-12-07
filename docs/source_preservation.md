# Source preservation and retrieval

The package contains every source needed for offline replay, each pinned by Git blob identity:

- the ALE task card and scorer from commit `4765b9f5…` (5 June 2026), in `upstream/`;
- the ALE licence files from the same commit, in `upstream/LICENSES/`;
- the three agent-visible FF5 input files from the ALE Hugging Face dataset at revision `e9a2674a…`, in `upstream/hf_ff5_input/`.

`results/hf_ff5_input_history.json` records a survey of 400 dataset revisions containing the three files (29 May to 22 October 2026). It was built from the Hugging Face `paths-info` API on 2026-12-07. The recorded identities are identical throughout. Offline replay validates the archived history's consistency and the pinned input bytes; it does not independently establish upstream history completeness or what instructions were delivered to Freehand.

The Freehand paper is cited by its versioned URL, https://arxiv.org/abs/2612.02442v1, and not redistributed. A copy downloaded on 2026-12-07 had SHA-256 `fae3142460044d19e8d57817cf93eb01a8ffaf31cba3cb2b051c286239d3c68c` (1,941,227 bytes).

`scripts/fetch_sources.py` re-downloads the pinned GitHub files and checks their blobs. With `--paper` it also fetches the versioned PDF into a private cache, and with `--hf-revision <40-character commit>` it fetches the three Hugging Face input files and checks them against their known blobs. The destination must be outside the release tree. A failed fetch is recorded as an error, never filled in. Retrieved bytes show what a source contains, not what any historical run did.

Example, from this directory:

```sh
python scripts/fetch_sources.py --dest ../source_cache --paper --hf-revision e9a2674a62f7d8069f136e642c10e8d8e9979dbf
```

No gated ALE reference files are requested. Do not publish a private cache by default.
