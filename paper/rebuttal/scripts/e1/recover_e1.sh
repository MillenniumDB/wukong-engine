#!/usr/bin/env bash
# E1 recovery (2026-12-15): re-extract neo4j r2's timed-out document team/10 (cached docs reused), then the QA runs
# the first pass skipped (neo4j r2, llamaindex r2 with 3 provider-blocked chunks kept as failures) or lost (neo4j r3,
# killed at 78/101; sys_typed resumes). Neo4j QAs run one at a time (memory).
cd "$(dirname "$0")/../../../uda-nba"
set -a; source /Users/juan/Investigacion/WUKONG/wukong-engine/.env; set +a
S=workspace-x6-s5/knowledge_model.json
export M1_ROOT=$PWD/runs/m1-root UDA_BENCH=$PWD/data/bench-u
N=runs/neo4j-graphrag-guid-s5-r2
cp $N/meta.json $N/meta.first-pass.json
mv $N/cache/team_10.json $N/team_10.first-pass.json
envs/neo4j-graphrag/bin/python ../rebuttal/scripts/e1/neo4j_guided_build.py --data data/docs --out $N --schema $S >> $N.log 2>&1
envs/tools/bin/python -c "import json,sys;m=json.load(open('$N/meta.json'));print('neo4j r2 failed',m['n_failed_chunks'],'calls',m['llm_calls_this_invocation']);sys.exit(m['n_failed_chunks']>0)" || exit 1
qa() { (cd m1 && ../envs/m1-harness/bin/python sys_typed.py $1 --run ../runs/$2 --schema ../$S --name $3 --today 2026-10-14 >> ../runs/m1-root/$3.log 2>&1; echo "QA $3 exit $? $(date +%H:%M)"); }
qa llamaindex llamaindex-guid-s5-r2 llamaindex_guid_s5_r2 &
qa neo4j neo4j-graphrag-guid-s5-r3 neo4j_guid_s5_r3
qa neo4j neo4j-graphrag-guid-s5-r2 neo4j_guid_s5_r2
wait; echo "recovery done $(date +%H:%M)"
