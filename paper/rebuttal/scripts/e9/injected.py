"""Answers whose final Cypher writes values in as literals (CASE ... WHEN ... THEN '<literal>' or THEN <number>,
or a RETURN of a quoted literal other than a group label): the agent supplying facts the graph does not hold.
    python3 injected.py <answers dir> [<system prefix> ...] [--flags]
"""
import json
import re
import sys
from pathlib import Path

PAT = re.compile(r"\bTHEN\s+('[^']*'|-?\d)", re.I)


def final_cypher(a):
    ok = [t for t in a.get('trace', []) if isinstance(t, dict) and t.get('cypher') and not t.get('error')]
    return ok[-1]['cypher'] if ok else ''


root = Path(sys.argv[1])
PREFIXES = tuple(a for a in sys.argv[2:] if a != '--flags')
flags = {}
for d in sorted(p for p in root.iterdir() if p.is_dir() and (not PREFIXES or p.name.startswith(PREFIXES))):
    files = sorted(d.glob('*.json'))
    hits = [f.stem for f in files if len(PAT.findall(final_cypher(json.loads(f.read_text())))) >= 2]
    flags[d.name] = hits
    print(f'{d.name:24s} {len(hits):3d}/{len(files)} answers inject values: {" ".join(hits)[:200]}')
if '--flags' in sys.argv:  # written to ./results/injected_flags.json (run from e9_heldout/)
    Path('results/injected_flags.json').write_text(json.dumps(flags, indent=1))
