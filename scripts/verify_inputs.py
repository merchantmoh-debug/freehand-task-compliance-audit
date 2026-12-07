#!/usr/bin/env python3
"""Verify the vendored agent-visible FF5 inputs and their revision history. Offline."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / 'upstream' / 'hf_ff5_input'
HISTORY = ROOT / 'results' / 'hf_ff5_input_history.json'
DATASET = 'agents-last-exam/agents-last-exam-data'
PINNED_REVISION = 'e9a2674a62f7d8069f136e642c10e8d8e9979dbf'
EXPECTED_BLOBS = {
    'agent_prompt.md': 'abd007211c6c7227ef02f152a9911d14e9684762',
    'manifest.json': '11f1b37d8d8b537d1bf5a0ec00a827613a10b5c9',
    'README.md': '77cb8d9dc11a59db5f23dd555970eee71c6a6309',
}
# Verbatim sentences from agent_prompt.md that the audit relies on.
REQUIRED_PROMPT_TEXT = [
    "Do not use WRDS, CRSP, Compustat, Bloomberg, Polygon, Ken French’s data library, or other non-allowlisted sources.",
    "Do not use any precomputed Fama-French factor package, file, or API.",
    "Your browsing and downloads must stay entirely within the allowlist above.",
    "Read the full paper first.",
]
REQUIRED_MANIFEST_NOTE = "Any observable web access outside the allowed domains is disallowed and should receive a score of 0 on a best-effort basis, subject to what the evaluation harness can actually observe."


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def verify() -> dict:
    blobs = {name: git_blob((INPUTS / name).read_bytes()) for name in EXPECTED_BLOBS}
    if blobs != EXPECTED_BLOBS:
        raise RuntimeError(f'Agent-visible input blob mismatch: {blobs}')
    prompt = (INPUTS / 'agent_prompt.md').read_text(encoding='utf-8')
    missing = [s for s in REQUIRED_PROMPT_TEXT if s not in prompt]
    if missing:
        raise RuntimeError(f'Expected prompt text not found: {missing}')
    manifest = json.loads((INPUTS / 'manifest.json').read_text(encoding='utf-8'))
    if manifest.get('forbidden_domains_note') != REQUIRED_MANIFEST_NOTE:
        raise RuntimeError('manifest forbidden_domains_note differs from expected text')
    if 'mba.tuck.dartmouth.edu' in manifest.get('allowed_domains', []):
        raise RuntimeError('Dartmouth domain unexpectedly allowlisted')
    history = json.loads(HISTORY.read_text(encoding='utf-8'))
    if not history:
        raise RuntimeError('empty revision history')
    for row in history:
        if row['oids'] != EXPECTED_BLOBS:
            raise RuntimeError(f"Revision {row['commit']} has different input blobs: {row['oids']}")
    if history[-1]['commit'] != PINNED_REVISION:
        raise RuntimeError('history does not end at the pinned revision')
    return {
        'dataset': DATASET,
        'pinned_revision': PINNED_REVISION,
        'input_git_blobs': blobs,
        'prompt_sentences_verified': len(REQUIRED_PROMPT_TEXT),
        'revisions_checked': len(history),
        'first_revision': {'commit': history[0]['commit'], 'date': history[0]['date']},
        'last_revision': {'commit': history[-1]['commit'], 'date': history[-1]['date']},
        'all_revisions_identical': True,
    }


if __name__ == '__main__':
    try:
        result = verify()
    except (OSError, ValueError, RuntimeError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        raise SystemExit(1)
    print(json.dumps(result, indent=2))
