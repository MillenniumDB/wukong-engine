#!/usr/bin/env bash
# E4 (rebuttal): Neo4j GraphRAG + E1 guidance, extraction with gpt-4.1-mini (frozen E1 prompts; only the model
# changes), one full build, then M1 QA with the unchanged agent (gpt-5.6-luna).
cd "$(dirname "$0")/../../../uda-nba"
set -a; source /Users/juan/Investigacion/WUKONG/wukong-engine/.env; set +a
S=workspace-x6-s5/knowledge_model.json; N=neo4j-graphrag-guid-mini-r1
envs/neo4j-graphrag/bin/python ../rebuttal/scripts/e1/neo4j_guided_build.py --data data/docs --out runs/$N --schema $S --model gpt-4.1-mini > runs/$N.log 2>&1
envs/tools/bin/python -c "import json,sys;m=json.load(open('runs/$N/meta.json'));print('$N failed',m['n_failed_chunks'],'nodes',m['post_resolution']['nodes']);sys.exit(m['n_failed_chunks']>0)" || exit 1
export M1_ROOT=$PWD/runs/m1-root UDA_BENCH=$PWD/data/bench-u
cd m1 && ../envs/m1-harness/bin/python sys_typed.py neo4j --run ../runs/$N --schema ../$S --name neo4j_guid_mini_r1 --today 2026-10-14 > ../runs/m1-root/neo4j_guid_mini_r1.log 2>&1
echo "QA exit $? $(date +%H:%M)"
