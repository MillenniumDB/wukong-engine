"""E2: Table 3 metrics for every ablation build (s0-s3 = runs/x6-s{0..3}-rN, s4 = runs/x6-s5-rN), with the
paper's scoring functions (paper/uda-nba/nba_quality.py, imported unchanged; conformance is measured against the
full schema, the target of every variant). Same per-run calls as nba_quality.main() for its Wukong rows.

    cd paper/uda-nba && envs/graphrag/bin/python ../rebuttal/scripts/e2/quality.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
UDA = HERE.parents[3] / 'uda-nba'
OUT = HERE.parents[2] / 'e2_ablation' / 'results'
sys.path.insert(0, str(UDA))

import pandas as pd  # noqa: E402
import e1_analysis as A  # noqa: E402
import nba_quality as Q  # noqa: E402

VARIANTS = {'s0': 'x6-s0', 's1': 'x6-s1', 's2': 'x6-s2', 's3': 'x6-s3', 's4': 'x6-s5'}


def main() -> None:
    gold = A.load_gold()
    rows = []
    for v, stem in VARIANTS.items():
        for r in (1, 2, 3):
            run = f'{stem}-r{r}'
            nodes, edges, _ = A.load_wukong(run)
            types = {i: n['type'] for i, n in nodes.items()}
            ndocs, _ = Q.wukong_docs(run)
            # current team: from the Player.current_team field when the variant's schema has it (s4), otherwise
            # from PlaysFor edges marked latest (the scorer's rule for graphs without the field)
            km = json.loads((A.RUNS / run / 'knowledge_model.json').read_text())
            field_team = 'current_team' in km['entity_types']['Player']['fields']
            rows.append({'variant': v, 'run': run, 'current_team_from': 'field' if field_team else 'PlaysFor latest', 'nodes': len(nodes), 'edges': len(edges),
                         **Q.gold_typed(run, gold, A.load_wukong, A.wukong_usage),
                         **Q.relations('Wukong', nodes, edges, gold, typed=True, field_team=field_team),
                         **Q.conformance(nodes, [(e['src'], e['dst'], e['label'], e['props']) for e in edges], types),
                         **Q.hallucination(nodes, Q.with_own_articles('Wukong', nodes, ndocs, gold), typed=True)})
            print(v, run, 'done', flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'graph_quality_runs.csv', index=False)
    num = df.select_dtypes('number').columns
    df.groupby('variant')[list(num)].agg(['mean', 'min', 'max']).to_csv(OUT / 'graph_quality_summary.csv')


if __name__ == '__main__':
    main()
