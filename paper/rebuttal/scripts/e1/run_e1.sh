#!/usr/bin/env bash
# E1 full runs: 3 builds each of Neo4j +guidance and LlamaIndex +guidance (frozen prompts,
# ../rebuttal/e1_guidance/configs/pilot_hashes.json), each followed by M1 QA with the submitted agent.
cd "$(dirname "$0")/../../../uda-nba"
set -a; source /Users/juan/Investigacion/WUKONG/wukong-engine/.env; set +a
S=workspace-x6-s5/knowledge_model.json
export M1_ROOT=$PWD/runs/m1-root UDA_BENCH=$PWD/data/bench-u
envs/tools/bin/python - <<'PY' || { echo "HASH MISMATCH: prompts not frozen"; exit 1; }
import json,hashlib,sys; from pathlib import Path
m=json.load(open('../rebuttal/e1_guidance/configs/pilot_hashes.json'))
for f in ('guidance.py',):  # the two wrappers changed only path lines when moved to paper/rebuttal (2026-12-16)
    if hashlib.sha256(Path('../rebuttal/scripts/e1/'+f).read_bytes()).hexdigest()[:16]!=m[f]: sys.exit(1)
PY
check() {  # fail loudly on any failed chunk or an empty build
  envs/tools/bin/python -c "
import json,sys; m=json.load(open('runs/$1/meta.json'))
bad=m.get('n_failed_chunks',0) or m.get('chunks_with_error',0)
n=m.get('n_nodes') or m.get('post_resolution',{}).get('nodes',0)
print('$1', 'failed', bad, 'nodes', n); sys.exit(1 if bad or not n else 0)"
}
qa() {  # $1 tool for sys_typed, $2 run dir, $3 name
  (cd m1 && ../envs/m1-harness/bin/python sys_typed.py $1 --run ../runs/$2 --schema ../$S --name $3 --today 2026-10-14 \
     > ../runs/m1-root/$3.log 2>&1; echo "QA $3 exit $? $(date +%H:%M)")
}
QA=()
for r in 1 2 3; do
  N=neo4j-graphrag-guid-s5-r$r; L=llamaindex-guid-s5-r$r
  envs/neo4j-graphrag/bin/python ../rebuttal/scripts/e1/neo4j_guided_build.py --data data/docs --out runs/$N --schema $S > runs/$N.log 2>&1 & a=$!
  envs/llamaindex/bin/python ../rebuttal/scripts/e1/llamaindex_guided_build.py --data data/docs --out runs/$L --schema $S > runs/$L.log 2>&1 & b=$!
  wait $a; echo "build $N exit $? $(date +%H:%M)"; wait $b; echo "build $L exit $? $(date +%H:%M)"
  check $N && { qa neo4j $N neo4j_guid_s5_r$r & QA+=($!); }
  check $L && { qa llamaindex $L llamaindex_guid_s5_r$r & QA+=($!); }
done
wait "${QA[@]}"
echo "all done $(date +%H:%M)"
