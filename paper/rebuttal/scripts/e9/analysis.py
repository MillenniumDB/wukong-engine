"""E9 analysis: macro F1 per system (mean over builds), per question class (selected.json) and per expressibility in
the submitted schema, paired Wukong minus each system (same bootstrap as m1/paired.py: per-question mean over builds,
5,000 resamples, seed 0, ties under 0.005).

    python3 analysis.py <scores dir with e9_<system>_r<n>.json> <out dir> [<injected_flags.json>]
With the flags file (injected.py), a second pass scores as 0 every answer whose final Cypher writes the values in
as literals (graph-only sensitivity; the detector misses literal name lists, so it is a lower bound on injection).
"""

import csv
import json
import random
import statistics as st
import sys
from pathlib import Path

SYSTEMS = ['wukong', 'neo4j', 'llamaindex', 'ontogpt', 'neo4j_guid', 'llamaindex_guid']
LABEL = {'wukong': 'Wukong', 'neo4j': 'Neo4j', 'llamaindex': 'LlamaIndex', 'ontogpt': 'OntoGPT',
         'neo4j_guid': 'Neo4j +guid', 'llamaindex_guid': 'LlamaIndex +guid'}
# Can the submitted schema (workspace-x6-s5) represent what the question needs? full: every filter and output column;
# partial: the rows can be found or some columns given, not all; none: the deciding fact has no field or relationship.
EXPRESSIBLE = {
    'h01': ('none', 'no arena or conference field'),
    'h02': ('full', 'City.state_name, LocatedIn'),
    'h03': ('partial', 'Owns; no business field'),
    'h04': ('partial', 'draft_pick, draft_year; no round or drafting team'),
    'h05': ('partial', 'Team.championships; no years'),
    'h06': ('partial', 'City.population; no census year'),
    'h07': ('none', 'no net worth field'),
    'h08': ('full', 'PlaysFor edges per player'),
    'h09': ('none', 'no championship years'),
    'h10': ('none', 'no conference field'),
    'h11': ('partial', 'City.population; no census year'),
    'h12': ('none', 'no conference field'),
    'h13': ('none', 'no conference field'),
    'h14': ('none', 'no career points field'),
    'h15': ('none', 'no WNBA ownership (Owns targets NBA teams)'),
    'h16': ('partial', 'LocatedIn, City.state_name; no arena'),
    'h17': ('partial', 'Owns.since_year; no business field'),
    'h18': ('partial', 'PlaysFor Bucks; tenure is latest/earlier, position Frontcourt/Backcourt'),
    'h19': ('none', 'no non-NBA teams'),
    'h20': ('partial', 'LocatedIn, championships; no years'),
    'h21': ('full', 'Team.championships, City.population, LocatedIn'),
    'h22': ('partial', 'PlaysFor Warriors, draft_pick; no round, tenure years'),
    'h23': ('none', 'no championship years or net worth'),
    'h24': ('full', 'City.population, LocatedIn, Team.championships'),
    'h25': ('partial', 'Owns.since_year; no business field'),
}


def boot(d, n=5000, seed=0):
    rnd = random.Random(seed)
    ms = sorted(st.mean(rnd.choices(d, k=len(d))) for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]


def main() -> None:
    scores, out = Path(sys.argv[1]), Path(sys.argv[2])
    flags = json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else None
    if flags:
        out = out / 'graph_only'
    sel = json.loads((Path(__file__).resolve().parents[2] / 'e9_heldout/selected.json').read_text())['questions']
    cls = {q['id']: q['type'] for q in sel}
    per_q, runs_rows = {}, []
    for s in SYSTEMS:
        runs = [(r, json.loads(p.read_text())) for r in (1, 2, 3) if (p := scores / f'e9_{s}_r{r}.json').exists()]
        if flags:
            runs = [(r, {u: {**x, 'macro_f1': 0.0 if u in flags.get(f'e9_{s}_r{r}', []) else x['macro_f1']}
                         for u, x in sc.items()}) for r, sc in runs]
        if not runs:
            continue
        for r, sc in runs:
            runs_rows.append({'system': LABEL[s], 'build': r, 'all': round(st.mean(x['macro_f1'] for x in sc.values()), 4),
                              'n': len(sc), 'unparsed': sum(not x['parsed'] for x in sc.values())})
        per_q[s] = {u: st.mean(sc[u]['macro_f1'] if u in sc else 0.0 for _, sc in runs) for u in cls}
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'e9_runs.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(runs_rows[0]))
        w.writeheader()
        w.writerows(runs_rows)
    groups = [('all', list(cls))] + [(c, [u for u in cls if cls[u] == c]) for c in ('Select', 'Filter', 'Agg', 'Join', 'Mixed')] \
        + [(f'expr:{e}', [u for u in cls if EXPRESSIBLE[u][0] == e]) for e in ('full', 'partial', 'none')]
    print('system builds  ' + '  '.join(f'{g}({len(us)})' for g, us in groups))
    for s in per_q:
        b = sum(1 for r in runs_rows if r['system'] == LABEL[s])
        print(f'{LABEL[s]:17s} {b}  ' + '  '.join(f'{st.mean(per_q[s][u] for u in us):.3f}' for _, us in groups))
    print('\npaired, Wukong minus each (all 25 questions; per-question mean over builds)')
    rows = []
    for s in per_q:
        if s == 'wukong':
            continue
        for g, us in groups:
            d = [per_q['wukong'][u] - per_q[s][u] for u in us]
            lo, hi = boot(d)
            row = {'vs': LABEL[s], 'group': g, 'n': len(d), 'mean_diff': round(st.mean(d), 3), 'ci_low': round(lo, 3),
                   'ci_high': round(hi, 3), 'wins': sum(x >= 0.005 for x in d), 'ties': sum(abs(x) < 0.005 for x in d),
                   'losses': sum(x <= -0.005 for x in d)}
            rows.append(row)
            if g in ('all', 'expr:full', 'expr:partial', 'expr:none'):
                print(f"  {LABEL[s]:17s} {g:13s} {row['mean_diff']:+.3f} [{row['ci_low']:+.3f}, {row['ci_high']:+.3f}] "
                      f"{row['wins']}/{row['ties']}/{row['losses']} (n={row['n']})")
    with (out / 'e9_paired.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with (out / 'e9_per_question.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['uid', 'class', 'expressible', 'note'] + [LABEL[s] for s in per_q])
        for u in cls:
            w.writerow([u, cls[u], *EXPRESSIBLE[u]] + [round(per_q[s][u], 3) for s in per_q])


if __name__ == '__main__':
    main()
