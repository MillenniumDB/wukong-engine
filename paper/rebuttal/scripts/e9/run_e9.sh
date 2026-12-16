#!/usr/bin/env bash
# E9: the 25 held-out questions through the unchanged M1 harness, on the existing graphs (no rebuild): Wukong s4 and
# the four typed baselines (Neo4j, LlamaIndex, OntoGPT; Neo4j/LlamaIndex +guidance from E1), three builds each.
# Separate M1 root (runs/e9/m1-root) with the held-out queries.json/questions.json and its own Kuzu loads of the
# same exports (the share is the main root's, symlinked). Then scoring with the held-out gold.
cd "$(dirname "$0")/../../../uda-nba"
set -a; source /Users/juan/Investigacion/WUKONG/wukong-engine/.env; set +a
R=$PWD/runs/e9/m1-root
mkdir -p $R/work
[ -e $R/input ] || ln -s $PWD/runs/m1-root/input $R/input
export M1_ROOT=$R UDA_BENCH=$PWD/runs/e9/bench
S=../workspace-x6-s5/knowledge_model.json
run() {  # $1 name, rest: harness command
  local n=$1; shift
  (cd m1 && ../envs/m1-harness/bin/python "$@" --name $n --today 2026-10-14 > $R/$n.log 2>&1; echo "$n exit $? $(date +%H:%M)")
}
for r in 1 2 3; do
  run e9_wukong_r$r sys_wukong.py --run ../runs/x6-s5-r$r &
  run e9_neo4j_r$r sys_typed.py neo4j --run ../runs/neo4j-graphrag-s5-r$r --schema $S &
  run e9_llamaindex_r$r sys_typed.py llamaindex --run ../runs/llamaindex-s5-r$r --schema $S &
  run e9_ontogpt_r$r sys_typed.py ontogpt --run ../runs/ontogpt-s5-r$r --schema $S &
  run e9_neo4j_guid_r$r sys_typed.py neo4j --run ../runs/neo4j-graphrag-guid-s5-r$r --schema $S &
  run e9_llamaindex_guid_r$r sys_typed.py llamaindex --run ../runs/llamaindex-guid-s5-r$r --schema $S &
  wait
done
(cd m1 && ../envs/m1-harness/bin/python score.py $(cd $R/work/answers && ls -d e9_*) > $R/scores.txt 2>&1)
echo "scored $(date +%H:%M)"
