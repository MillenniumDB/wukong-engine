"""E2 reconciliation audit, s3 vs s4 (s3 = runs/x6-s3-rN, s4 = runs/x6-s5-rN), from the stored exports.

  1. Edges: the s4 identity policies (PlaysFor by endpoints + tenure, LocatedIn and Owns by endpoints) applied to
     each s3 graph, against the edges s4 actually has; distinct endpoint pairs; maximum repetition.
  2. Wrong attribute values: every gold cell whose matched values are all wrong (x6_analysis rules), per build,
     with the cells wrong in every build of one variant and not the other.
  3. Split entities: the gold entities matched by more than one node, per build, with their node names.

    cd paper/uda-nba && envs/graphrag/bin/python ../rebuttal/scripts/e2/reconciliation_audit.py \
        > ../rebuttal/e2_ablation/results/reconciliation_audit.txt
"""

import sys
from collections import Counter, defaultdict
from pathlib import Path

UDA = Path(__file__).resolve().parents[3] / 'uda-nba'
sys.path.insert(0, str(UDA))
import e1_analysis as A  # noqa: E402
import x6_analysis as X  # noqa: E402

VARIANTS = {'s3': 'x6-s3', 's4': 'x6-s5'}
S4_KEY = {'PlaysFor': lambda e: (e['src'], e['dst'], e['props'].get('tenure')),
          'LocatedIn': lambda e: (e['src'], e['dst']), 'Owns': lambda e: (e['src'], e['dst'])}


def wrong_cells(nodes, edges, gold):
    m = A.Matcher('Wukong', nodes)
    adj = defaultdict(list)
    for e in edges:
        adj[e['src']].append(e)
        adj[e['dst']].append(e)
    out = {}
    for e in gold:
        ids = set().union(*m.match(e))
        for k, v in e['attrs'].items():
            if A.empty(v):
                continue
            got = ([x['props'].get('since_year') for i in ids for x in adj[i] if x['label'] == 'Owns'] if k == 'own_year'
                   else [nodes[i]['attrs'].get(X.FIELD.get(k, k)) for i in ids])
            got = [g for g in got if g]
            if got and not any(X.lenient_equal(v, g, k) for g in got):
                out[(e['kind'], e['id'], k)] = (v, sorted(set(map(str, got))))
    return out


def splits(nodes, gold):
    m = A.Matcher('Wukong', nodes)
    out = []
    for e in gold:
        ids = set().union(*m.match(e))
        if len(ids) > 1:
            out.append((e['kind'], e['id'], sorted(nodes[i]['name'] for i in ids)))
    return out


def main() -> None:
    gold = A.load_gold()
    wrong = {}
    print('# 1. Edges: s4 identity policies applied to each graph')
    for v, stem in VARIANTS.items():
        for r in (1, 2, 3):
            nodes, edges, _ = A.load_wukong(f'{stem}-r{r}')
            parts = []
            for lab, key in S4_KEY.items():
                es = [e for e in edges if e['label'] == lab]
                g = Counter(key(e) for e in es)
                pairs = {(e['src'], e['dst']) for e in es}
                parts.append(f'{lab} edges {len(es)} -> {len(g)} under s4 policy, {len(pairs)} distinct pairs, '
                             f'max repetition {max(g.values()) if g else 0}')
            pf = Counter((e['src'], e['dst']) for e in edges if e['label'] == 'PlaysFor')
            both = sum(1 for p in pf if {e['props'].get('tenure') for e in edges
                                         if e['label'] == 'PlaysFor' and (e['src'], e['dst']) == p} >= {'latest', 'earlier'}) \
                if v == 's4' else None
            print(f'{v} {stem}-r{r}: ' + ' | '.join(parts) + (f' | PlaysFor pairs with both tenures: {both}' if both is not None else ''))
            wrong[(v, r)] = wrong_cells(nodes, edges, gold)
            sp = splits(nodes, gold)
            print(f'    split entities: {len(sp)}: ' + '; '.join(f'{k}#{i} {names}' for k, i, names in sp))
    print('\n# 2. Wrong attribute values (all matched values wrong), per build')
    for (v, r), w in wrong.items():
        print(f'{v} r{r}: {len(w)} {dict(Counter(k[2] for k in w))}')
    every = {v: set.intersection(*(set(wrong[(v, r)]) for r in (1, 2, 3))) for v in VARIANTS}
    print(f'wrong in every s3 build: {len(every["s3"])}; every s4 build: {len(every["s4"])}; both: {len(every["s3"] & every["s4"])}')
    for a, b in (('s4', 's3'), ('s3', 's4')):
        for k in sorted(every[a] - every[b]):
            print(f'  only {a}: {k} gold {wrong[(a, 1)][k][0]!r} got {wrong[(a, 1)][k][1]}; '
                  f'in {b}: ' + ', '.join(str(wrong[(b, r)].get(k, ('', 'right'))[1]) for r in (1, 2, 3)))


if __name__ == '__main__':
    main()
