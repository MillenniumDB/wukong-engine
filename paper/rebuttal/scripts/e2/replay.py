"""E2: replay the same Cypher on the s3 and s4 graphs of one build index, to separate graph contents from query
generation.

For every question, the query whose rows became the answer (the last attempt that ran without error, as in
sys_wukong.answer) is taken from s4's answers (wukong_s5_rN) and run on s3's Kuzu database (abl_s3_rN), and s3's
query is run on s4's database. Results are written as answer files (replay_s4q_on_s3_rN, replay_s3q_on_s4_rN) and
scored with the unchanged m1/score.py; a query that fails on the other graph (e.g. it reads Player.current_team,
which s3 does not have) is recorded with its error and counted as incompatible, not scored as a 0.

Run from paper/uda-nba/m1 with the M1 harness environment and M1_ROOT set:
    ../envs/m1-harness/bin/python ../../rebuttal/scripts/e2/replay.py 1 2 3
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import kuzu  # noqa: E402
from common import WORK  # noqa: E402
from sys_wukong import run_cypher  # noqa: E402

PAIRS = {'s4q_on_s3': ('wukong_s5_r{r}', 'abl_s3_r{r}'), 's3q_on_s4': ('abl_s3_r{r}', 'wukong_s5_r{r}')}


def final_query(answer: dict) -> str | None:
    ran = [t for t in answer['trace'] if t.get('cypher') and t.get('error') is None]
    return ran[-1]['cypher'] if ran else None


def main() -> None:
    for r in sys.argv[1:]:
        for tag, (qsys, gsys) in PAIRS.items():
            qsys, gsys = qsys.format(r=r), gsys.format(r=r)
            conn = kuzu.Connection(kuzu.Database(str(WORK / 'kuzu' / gsys / 'graph.kz'), read_only=True))
            out = WORK / 'answers' / f'replay_{tag}_r{r}'
            out.mkdir(parents=True, exist_ok=True)
            stats = {'questions': 0, 'no_query': 0, 'incompatible': 0, 'replayed': 0}
            for f in sorted((WORK / 'answers' / qsys).glob('*.json')):
                a = json.loads(f.read_text())
                stats['questions'] += 1
                cy = final_query(a)
                if cy is None:
                    stats['no_query'] += 1
                    continue
                rows, err = run_cypher(conn, cy)
                if err:
                    stats['incompatible'] += 1
                    (WORK / 'replay_incompatible').mkdir(exist_ok=True)
                    with (WORK / 'replay_incompatible' / f'replay_{tag}_r{r}.jsonl').open('a') as g:
                        g.write(json.dumps({'uid': a['uid'], 'cypher': cy, 'error': err}) + '\n')
                    continue
                stats['replayed'] += 1
                (out / f.name).write_text(json.dumps({'uid': a['uid'], 'rows': rows,
                                                      'trace': [{'replay_of': qsys, 'on': gsys, 'cypher': cy}]},
                                                     indent=1, default=str))
            print(f'replay_{tag}_r{r}', stats, flush=True)


if __name__ == '__main__':
    main()
