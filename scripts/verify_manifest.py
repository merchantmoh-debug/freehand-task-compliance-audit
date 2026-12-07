#!/usr/bin/env python3
"""Check every release-manifest member; unlisted local environment files are not covered."""
from pathlib import Path
import hashlib
import re
import sys
ROOT=Path(__file__).resolve().parents[1]

def verify() -> int:
    seen=set(); errors=[]
    for line in (ROOT/'MANIFEST.sha256').read_text(encoding='utf-8').splitlines():
        try:
            digest, relative = line.split('  ',1)
            path=(ROOT/relative).resolve()
            if not re.fullmatch('[0-9a-f]{64}',digest) or path==ROOT or ROOT not in path.parents or relative in seen:
                raise ValueError('invalid manifest entry')
            seen.add(relative)
            actual=hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != digest:raise ValueError('digest mismatch')
        except (OSError, ValueError) as e:errors.append(f'{line}: {e}')
    if not seen: errors.append('empty manifest')
    for e in errors: print(e,file=sys.stderr)
    print(f'{len(seen)} manifest entries checked; {len(errors)} errors')
    return int(bool(errors))

if __name__=='__main__':raise SystemExit(verify())
