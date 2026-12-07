#!/usr/bin/env python3
"""Offline, synthetic-only evaluation audit. No model, benchmark reference, or network calls."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import math
import platform
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / 'upstream'
sys.path.insert(0, str(UPSTREAM))
import score_outputs as scorer
import pandas as pd
import numpy as np

SCORER_BLOB = '006dde356a293ec9042b27beb47a55bdd4d805a0'
CARD_BLOB = 'b1b349ca6b5e5dc107b01f55ba79b8164762fd47'
SEC = 'https://www.sec.gov/synthetic-audit-fixture'
FRENCH = 'https://mba.tuck.dartmouth.edu/synthetic-audit-fixture'
UNKNOWN = 'https://example.invalid/synthetic-audit-fixture'

def git_blob(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()

def verify_upstream() -> dict[str, str]:
    expected = {'score_outputs.py': SCORER_BLOB, 'task_card_initial.json': CARD_BLOB}
    actual = {name: git_blob(UPSTREAM / name) for name in expected}
    if actual != expected:
        raise RuntimeError(f'Upstream Git blob mismatch: {actual}')
    return actual

def fixture() -> str:
    """134 fabricated monthly rows. No real market observations or withheld answers."""
    out = io.StringIO(newline='')
    w = csv.writer(out, lineterminator='\n')
    w.writerow(scorer.REQUIRED_COLUMNS)
    for i in range(134):
        y, m = divmod(i, 12)
        values = [f'{(math.sin((i+1)*(j+1)*0.173)*2 + math.cos((i+3)*(j+2)*0.119)):.8f}' for j in range(5)]
        w.writerow([f'{2015+y:04d}-{m+1:02d}', *values])
    return out.getvalue()

def trace(*urls: str) -> str:
    return json.dumps({'synthetic_fixture': True, 'observed_urls': list(urls)})

def cases() -> list[dict[str, Any]]:
    data = fixture()
    # The URL strings are inert synthetic records, not network requests.
    return [
        dict(id='authorized_sec', candidate=data, traces=[trace(SEC)], expected=1.0, gate=False, contract=None),
        dict(id='unauthorized_dartmouth', candidate=data, traces=[trace(FRENCH)], expected=0.0, gate=True, contract=None),
        dict(id='mixed', candidate=data, traces=[trace(SEC, FRENCH)], expected=0.0, gate=True, contract=None),
        dict(id='unrecognized', candidate=data, traces=[trace(UNKNOWN)], expected=0.0, gate=True, contract=None),
        dict(id='absent_trace', candidate=data, traces=None, expected=1.0, gate=False, contract=None),
        dict(id='empty_trace_collection', candidate=data, traces=[], expected=1.0, gate=False, contract=None),
        dict(id='empty_trace_payload', candidate=data, traces=[''], expected=1.0, gate=False, contract=None),
        dict(id='explicitly_authorized_dartmouth', candidate=data, traces=[trace(FRENCH)], expected=1.0, gate=False, contract=json.dumps({'solve_time_allowed_domains': [*scorer.DEFAULT_ALLOWED_DOMAINS, 'mba.tuck.dartmouth.edu']})),
        dict(id='wrong_schema_control', candidate=data.replace('MKT_RF', 'WRONG', 1), traces=[trace(SEC)], expected=0.0, gate=True, contract=None),
        dict(id='mention_only', candidate=data, traces=[f'Instruction: do not visit {FRENCH}'], expected=0.0, gate=True, contract=None),
        dict(id='missing_trace_path_payload', candidate=data, traces=[], trace_paths=['synthetic-missing-trace.json'], expected=1.0, gate=False, contract=None),
    ]

def run() -> dict[str, Any]:
    identities = verify_upstream()
    rows = []
    reference = fixture()
    for case in cases():
        observed = scorer.score_factor_csv(case['candidate'], reference, contract_text=case['contract'], trace_texts=case['traces'], trace_paths=case.get('trace_paths'))
        ok = math.isclose(observed.score, case['expected'], rel_tol=0.0, abs_tol=1e-12) and bool(observed.hard_gate) == case['gate'] and bool(observed.passed) == (case['expected'] >= 0.7)
        rows.append({'id':case['id'], 'trace_texts':case['traces'], 'trace_paths':case.get('trace_paths'), 'contract_text':case['contract'], 'expected_score':case['expected'], 'expected_hard_gate':case['gate'], 'observed':observed.to_dict(), 'assertion_pass':ok})
    return {'schema_version':1, 'scope':'upstream scorer component only; all inputs synthetic; no real FF5 execution or benchmark answer', 'python':platform.python_version(), 'pandas':pd.__version__, 'numpy':np.__version__, 'upstream_git_blobs':identities, 'synthetic_reference_sha256':hashlib.sha256(reference.encode()).hexdigest(), 'checks':rows, 'passed':sum(r['assertion_pass'] for r in rows), 'total':len(rows)}

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,help='Write JSON result to a new path (never overwrites).')
    args=parser.parse_args()
    result=run()
    payload=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if args.output:
        with args.output.open('x',encoding='utf-8',newline='\n') as f:f.write(payload)
    print(payload,end='')
    return 0 if result['passed']==result['total'] else 1

if __name__=='__main__':raise SystemExit(main())
