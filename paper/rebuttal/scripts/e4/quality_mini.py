"""E4: Table 3 metrics of the Neo4j GraphRAG +guidance build with gpt-4.1-mini (runs/neo4j-graphrag-guid-mini-r1),
scored by the submitted scorer (nba_quality.py, unchanged), outputs redirected to e4_small_model/neo4j_guid_mini/.

    cd paper/uda-nba && envs/graphrag/bin/python ../rebuttal/scripts/e4/quality_mini.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
UDA = HERE.parents[2] / 'uda-nba'
sys.path.insert(0, str(UDA))
import nba_quality as Q  # noqa: E402

NAME = 'Neo4j-GraphRAG +guidance (gpt-4.1-mini)'
out = HERE.parents[1] / 'e4_small_model' / 'neo4j_guid_mini'
(out / 'report').mkdir(parents=True, exist_ok=True)
Q.OUT, Q.HERE = out, out
Q.TYPED.clear()
Q.TYPED[NAME] = ['neo4j-graphrag-guid-mini-r1']
native_docs = Q.common_docs
Q.common_docs = lambda system, run, raw: native_docs('Neo4j-GraphRAG', run, raw)
Q.main()
