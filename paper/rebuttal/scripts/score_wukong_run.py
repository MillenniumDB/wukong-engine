"""Table-3 metrics for one Wukong run folder, with the paper's own scoring code (paper/uda-nba/nba_quality.py).

    python score_wukong_run.py <repo paper/uda-nba dir> <runs root> <run name> [<paper runs.csv for comparison>]

<runs root>/<run name>/exports/neo4j and <runs root>/<run name>.log must exist; <runs root>/../data/{docs,ground_truth/Player}
and <runs root>/../workspace-x6-s5 as in the repository layout.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, sys.argv[1])
import e1_analysis as A  # noqa: E402

runs = Path(sys.argv[2]).resolve()
A.RUNS, A.GOLD, A.DOCS = runs, runs.parent / 'data/ground_truth/Player', runs.parent / 'data/docs'
import nba_quality as Q  # noqa: E402  (reads A.RUNS at import: HERE, DOCS, KM)

run = sys.argv[3]
gold = A.load_gold()
nodes, edges, prov = A.load_wukong(run)
types = {i: n['type'] for i, n in nodes.items()}
ndocs, _ = Q.wukong_docs(run)
row = {'system': run, 'run': run, 'nodes': len(nodes), 'edges': len(edges),
       **Q.gold_typed(run, gold, A.load_wukong, A.wukong_usage),
       **Q.relations('Wukong', nodes, edges, gold, typed=True, field_team=True),
       **Q.conformance(nodes, [(e['src'], e['dst'], e['label'], e['props']) for e in edges], types),
       **Q.hallucination(nodes, Q.with_own_articles('Wukong', nodes, ndocs, gold), typed=True)}
df = pd.DataFrame([row])
if len(sys.argv) > 4:
    paper = pd.read_csv(sys.argv[4])
    paper = paper[paper.system == 'Wukong s5']
    df = pd.concat([df, paper], ignore_index=True)
with pd.option_context('display.width', 250, 'display.max_columns', 60, 'display.max_rows', 80):
    print(df.set_index('run').T)
df.to_csv(runs / f'{run}.quality.csv', index=False)
