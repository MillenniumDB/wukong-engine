"""E2 QA analysis: per-variant macro F1 (overall and per question class), paired deltas between consecutive variants,
and the s3/s4 Cypher replay, from the per-question scores of m1/score.py.

Variants: s0-s3 = abl_s{0..3}_rN, s4 = wukong_s5_rN (the submitted s4 QA). Paired deltas follow m1/paired.py: per
question, the mean over the three builds; mean difference with a 95% bootstrap interval over questions (5,000
resamples, seed 0); wins/ties/losses with ties under 0.005.

Replay: for build r, the same final query on both graphs. "graph effect" = F1 of a query on its own graph minus F1
of the same query on the other graph, over the questions whose query ran on both (incompatible queries, e.g. ones
reading Player.current_team on s3, are excluded and counted).

    cd paper/uda-nba && envs/m1-harness/bin/python ../rebuttal/scripts/e2/qa_analysis.py <scores dir> <out dir>
"""

import csv
import json
import random
import statistics as st
import sys
from pathlib import Path

TYPES = ('Select', 'Filter', 'Agg', 'Join', 'Mixed')
VAR = {'s0': 'abl_s0_r{r}', 's1': 'abl_s1_r{r}', 's2': 'abl_s2_r{r}', 's3': 'abl_s3_r{r}', 's4': 'wukong_s5_r{r}'}


def boot(diffs, n=5000, seed=0):
    rnd = random.Random(seed)
    ms = sorted(st.mean(rnd.choices(diffs, k=len(diffs))) for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]


def paired(a, b):
    us = sorted(set(a) & set(b))
    d = [a[u] - b[u] for u in us]
    lo, hi = boot(d)
    return {'n': len(us), 'mean_diff': round(st.mean(d), 3), 'ci_low': round(lo, 3), 'ci_high': round(hi, 3),
            'wins': sum(x >= 0.005 for x in d), 'ties': sum(abs(x) < 0.005 for x in d), 'losses': sum(x <= -0.005 for x in d)}


def main() -> None:
    scores, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    load = lambda s: json.loads((scores / f'{s}.json').read_text())  # noqa: E731
    have = {v: [r for r in (1, 2, 3) if (scores / f'{t.format(r=r)}.json').exists()] for v, t in VAR.items()}
    per_q, rows, types = {}, [], {}
    for v, t in VAR.items():
        runs = [load(t.format(r=r)) for r in have[v]]
        if not runs:
            continue
        for i, sc in enumerate(runs):
            row = {'variant': v, 'build': have[v][i]}
            for c in TYPES + ('all',):
                row[c] = round(st.mean(x['macro_f1'] for x in sc.values() if c == 'all' or x['type'] == c), 4)
            row['unparsed'] = sum(not x['parsed'] for x in sc.values())
            rows.append(row)
            types.update({u: x['type'] for u, x in sc.items()})
        common = set.intersection(*(set(sc) for sc in runs))
        per_q[v] = {u: st.mean(sc[u]['macro_f1'] for sc in runs) for u in common}
    with (out / 'qa_variants_runs.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print('variant  builds  ' + '  '.join(TYPES) + '  all (min-max)')
    for v in VAR:
        rs = [r for r in rows if r['variant'] == v]
        if rs:
            print(f'{v}  {len(rs)}  ' + '  '.join(f'{st.mean(r[c] for r in rs):.2f}' for c in TYPES)
                  + f'  {st.mean(r["all"] for r in rs):.3f} ({min(r["all"] for r in rs):.3f}-{max(r["all"] for r in rs):.3f})')
    print('\npaired deltas (later minus earlier variant), all questions and per class')
    deltas = []
    vs = list(VAR)
    for a, b in zip(vs[1:], vs[:-1]):
        if a in per_q and b in per_q:
            for c in ('all',) + TYPES:
                pa = {u: x for u, x in per_q[a].items() if c == 'all' or types[u] == c}
                pb = {u: x for u, x in per_q[b].items() if c == 'all' or types[u] == c}
                d = {'comparison': f'{a}-{b}', 'class': c, **paired(pa, pb)}
                deltas.append(d)
                print(f"  {a}-{b} {c:6} {d['mean_diff']:+.3f} [{d['ci_low']:+.3f}, {d['ci_high']:+.3f}]  "
                      f"{d['wins']}/{d['ties']}/{d['losses']}  (n={d['n']})")
    with (out / 'qa_variant_deltas.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(deltas[0]))
        w.writeheader()
        w.writerows(deltas)
    print('\nreplay: same query, own graph minus the other graph (questions whose query ran on both)')
    rep = []
    for tag, own_t, other in (('s4 queries', 'wukong_s5_r{r}', 'replay_s4q_on_s3_r{r}'),
                              ('s3 queries', 'abl_s3_r{r}', 'replay_s3q_on_s4_r{r}')):
        own_q, oth_q = {}, {}
        for r in (1, 2, 3):
            o, x = load(own_t.format(r=r)), load(other.format(r=r))
            for u in x:
                own_q.setdefault(u, []).append(o[u]['macro_f1'])
                oth_q.setdefault(u, []).append(x[u]['macro_f1'])
        own_m = {u: st.mean(v) for u, v in own_q.items()}
        oth_m = {u: st.mean(v) for u, v in oth_q.items()}
        for c in ('all',) + TYPES:
            a = {u: v for u, v in own_m.items() if c == 'all' or types[u] == c}
            b = {u: v for u, v in oth_m.items() if c == 'all' or types[u] == c}
            d = {'queries': tag, 'class': c, 'own_graph_mean': round(st.mean(a.values()), 3),
                 'other_graph_mean': round(st.mean(b.values()), 3), **paired(a, b)}
            rep.append(d)
            print(f"  {tag} {c:6} own {d['own_graph_mean']:.3f} other {d['other_graph_mean']:.3f}  "
                  f"{d['mean_diff']:+.3f} [{d['ci_low']:+.3f}, {d['ci_high']:+.3f}]  {d['wins']}/{d['ties']}/{d['losses']}  (n={d['n']})")
    with (out / 'qa_replay.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rep[0]))
        w.writeheader()
        w.writerows(rep)


if __name__ == '__main__':
    main()
