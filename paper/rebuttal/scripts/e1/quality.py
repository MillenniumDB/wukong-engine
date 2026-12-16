"""E1: Table 3 metrics for the submitted builds plus the guidance-matched builds.

Runs the submitted scorer (nba_quality.py, imported unchanged) with its outputs
redirected to paper/rebuttal/e1_guidance/results/quality/ so runs/quality/ and report/ are not touched.
Guided builds (runs/<tool>-guid-s5-rN) are added as extra TYPED systems when their
graph exists; their rows are scored by exactly the same functions.

    envs/graphrag/bin/python ../rebuttal/scripts/e1/quality.py            # reproduce + guided
    envs/graphrag/bin/python ../rebuttal/scripts/e1/quality.py --repro    # submitted systems only
"""

import sys
from pathlib import Path

E1 = Path(__file__).resolve().parent
UDA = E1.parents[2] / 'uda-nba'  # scripts/e1 -> paper/uda-nba
sys.path.insert(0, str(UDA))

import nba_quality as Q  # noqa: E402

GUIDED = {'Neo4j-GraphRAG +guidance': 'neo4j-graphrag-guid-s5', 'LlamaIndex +guidance': 'llamaindex-guid-s5'}
OUT = E1.parents[1] / 'e1_guidance' / 'results' / 'quality'


def main() -> None:
    repro = '--repro' in sys.argv
    out = OUT / ('repro' if repro else 'e1')
    (out / 'report').mkdir(parents=True, exist_ok=True)
    Q.OUT, Q.HERE = out, out  # HERE is only used at runtime for report/nba_quality_table.tex
    if not repro:
        for name, stem in GUIDED.items():
            runs = [f'{stem}-r{r}' for r in (1, 2, 3) if (Q.A.RUNS / f'{stem}-r{r}' / 'graph' / 'nodes.jsonl').exists()]
            if runs:
                Q.TYPED[name] = runs
        native_docs = Q.common_docs
        Q.common_docs = lambda system, run, raw: native_docs(system.replace(' +guidance', ''), run, raw)
    print('typed systems:', {k: v for k, v in Q.TYPED.items()})
    Q.main()


if __name__ == '__main__':
    main()
