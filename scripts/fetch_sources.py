#!/usr/bin/env python3
"""Optional network-enabled archival retrieval, not needed for synthetic replay."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 50 * 1024 * 1024


def fetch(url: str) -> bytes:
    if not url.startswith('https://'):
        raise ValueError('Only HTTPS is supported')
    req = urllib.request.Request(url, headers={'User-Agent': 'Independent-ALE-Audit/0.1 (archival retrieval)'})
    with urllib.request.urlopen(req, timeout=60) as response:
        if not response.geturl().startswith('https://'):
            raise ValueError('Non-HTTPS redirect refused')
        data = response.read(LIMIT + 1)
    if not data or len(data) > LIMIT:
        raise ValueError('Empty or oversized response')
    return data


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def archive(dest: Path, name: str, data: bytes) -> None:
    path = dest / name
    if path.exists():
        if path.read_bytes() != data:
            raise FileExistsError(f'Existing evidence differs: {name}; use a new destination')
        return
    with path.open('xb') as stream:
        stream.write(data)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dest', required=True, type=Path, help='New private source-cache directory outside public release')
    p.add_argument('--paper', action='store_true', help='Retrieve versioned original PDF for lawful private preservation')
    p.add_argument('--hf-revision', help='Full 40-character dataset commit; the three agent-visible files are checked against their known Git blobs')
    a = p.parse_args()
    dest = a.dest.resolve()
    if dest == ROOT or ROOT in dest.parents:
        p.error('Source cache must be outside public release directory')
    if a.hf_revision and not re.fullmatch(r'[0-9a-f]{40}', a.hf_revision):
        p.error('HF revision must be a full lowercase 40-character commit ID')
    dest.mkdir(parents=True, exist_ok=True)
    manifest = dest / 'retrieval_receipt.json'
    if manifest.exists():
        p.error('Use a new destination for a new retrieval receipt')
    registry = json.loads((ROOT / 'docs/sources.json').read_text(encoding='utf-8'))
    jobs = [(s['id'], s['raw_url'], s['id'] + '_' + Path(s['path']).name, s['git_blob_sha1'], 'git') for s in registry['sources'] if s['kind'] == 'github_file']
    if a.paper:
        jobs.append(('freehand_paper', 'https://arxiv.org/pdf/2612.02442v1', 'freehand_2612.02442v1.pdf', None, 'pdf'))
    if a.hf_revision:
        # Known blobs: identical at all 400 data commits that contain these files
        # (2026-05-29 through 2026-10-22; see results/hf_ff5_input_history.json).
        known = {'agent_prompt.md': 'abd007211c6c7227ef02f152a9911d14e9684762',
                 'manifest.json': '11f1b37d8d8b537d1bf5a0ec00a827613a10b5c9',
                 'README.md': '77cb8d9dc11a59db5f23dd555970eee71c6a6309'}
        base = f'https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/{a.hf_revision}/tasks/business_finance/ff5_public_reconstruction/base/input/'
        jobs.extend((f'hf_{name}', base+name, f'hf_{name}', known[name], 'json' if name.endswith('.json') else 'text') for name in known)
    receipts = []
    for id_, url, name, expected, kind in jobs:
        record = {'id':id_, 'url':url, 'path':name, 'expected_git_blob':expected}
        try:
            data = fetch(url)
            if expected and git_blob(data) != expected:
                raise ValueError('Git blob mismatch')
            if kind == 'pdf' and not data.startswith(b'%PDF-'):
                raise ValueError('Not a PDF')
            if kind in ('text','json'):
                decoded = data.decode('utf-8')
                if decoded.lstrip().lower().startswith(('<html','<!doctype html')):
                    raise ValueError('Unexpected HTML response')
                if kind == 'json': json.loads(decoded)
            archive(dest, name, data)
            record.update(status='RETRIEVED', bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), git_blob=git_blob(data) if expected else None)
        except (OSError, ValueError, urllib.error.URLError) as e:
            record.update(status='ERROR', error=str(e))
        receipts.append(record)
        print(id_, record['status'], flush=True)
    with manifest.open('x', encoding='utf-8') as f:
        json.dump({'records':receipts,'hf_revision':a.hf_revision,'note':'Retrieved bytes do not establish original run identity; private cache not for automatic redistribution.'}, f, indent=2)
        f.write('\n')
    return int(any(r['status'] != 'RETRIEVED' for r in receipts))

if __name__ == '__main__':
    raise SystemExit(main())
