#!/usr/bin/env bash
# E2: M1 QA on the ablation builds s0-s3 (repo runs/x6-s{0..3}-r{1,2,3}), three builds each. Paper-s4 is
# runs/x6-s5-r*, whose QA (wukong_s5_r*) is reused: same exports, same harness (no m1/ change since 52d1065).
cd "$(dirname "$0")/../../../uda-nba/m1"
set -a; source /Users/juan/Investigacion/WUKONG/wukong-engine/.env; set +a
export M1_ROOT=$PWD/../runs/m1-root UDA_BENCH=$PWD/../data/bench-u
for s in 0 1 2 3; do
  ( for r in 1 2 3; do
      ../envs/m1-harness/bin/python ../../rebuttal/scripts/e2/qa_variant.py --run ../runs/x6-s$s-r$r \
        --name abl_s${s}_r$r --today 2026-10-14 > ../runs/m1-root/abl_s${s}_r$r.log 2>&1
      echo "QA abl_s${s}_r$r exit $? $(date +%H:%M)"
    done ) &
done
wait; echo "all done $(date +%H:%M)"
