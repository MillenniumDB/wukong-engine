#!/bin/zsh
# Two more NBA builds with gpt-4.1-mini (same files as e4-mini-r1), then the paper's QA protocol on each.
set -u
cd ~/wukong-rebuttal
export OPENAI_API_KEY="$(security find-generic-password -s openai-wukong -w)"
M1=/Users/ferradest/Documents/IDIA/Publications/WWW-Wukong/wukong-engine/paper/uda-nba/m1
for r in 2 3; do
  echo "build r$r start: $(date)"
  envs/wukong/bin/wukong run runs/e4-mini-r$r share/uda-nba-share/data/docs --config runs/e4-mini-r$r/config.toml -v > runs/e4-mini-r$r.log 2>&1
  echo "build r$r exit=$? end: $(date)"
done
for r in 2 3; do
  echo "qa r$r start: $(date)"
  (cd $M1 && M1_ROOT=$HOME/wukong-rebuttal/m1 UDA_BENCH=$HOME/wukong-rebuttal/benchmarks/UDA-Bench \
    $HOME/wukong-rebuttal/envs/harness/bin/python sys_wukong.py --run $HOME/wukong-rebuttal/runs/e4-mini-r$r --name wukong_mini_r$r --today 2026-10-14) > runs/e4-mini-r$r.qa.log 2>&1
  echo "qa r$r exit=$? end: $(date)"
done
echo "all done: $(date)"
