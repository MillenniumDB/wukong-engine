# Rebuttal evidence, TheWebConf 2027 submission 4301

Reviews received 15 December 2026; rebuttal window 15–20 December. This folder holds what was computed for the
rebuttal, organized by the experiment labels of the plan (E1–E11). Nothing here changes the engine or the paper's
committed results. Raw builds (staging DBs, exports) are not in git; see "Not in git" at the end.

## Notes

- `notes/rebuttal_draft_en.md`: the draft response, one section per reviewer, with `[PENDING]` markers.
- `notes/plan_notes_es.md`: the working notes behind the numbers (Spanish), section per experiment.
- `notes/E11_facts_en.md`: implementation facts checked against the code (`paper-experiments` at `2a94012`),
  with file paths, for the specification questions.
- `notes/E9_preguntas_es.md`: rules for writing the held-out QA questions by hand.

## Results, by experiment

| Label | What | Status | Files |
|---|---|---|---|
| E3 | QA counting only the first Cypher attempt, recounted from the stored traces | done | `e3_one_attempt/one_attempt.txt`, per-question scores `e3_one_attempt/*.json` |
| E4 | NBA build with a smaller model, `gpt-4.1-mini`, schema and configuration of the paper (model is the only change) | three builds and their QA done; open-weight model pending (needs a GPU) | `e4_small_model/` (config, Table 3 rows `e4-mini-r{1,2,3}.quality.csv`, build logs, `qa/` answers and per-question scores of each build) |
| E6 | Error breakdown of the three ontology-only Text2KGBench builds | done | `e6_error_breakdown/e6_report_r{1,2,3}_primary.md` |
| E7 | Query-usable recall of LightRAG and GraphRAG (three levels) | done; KGGen pending its graph | `e7_strict_recall/strict_recall.txt` |
| E8 | Validation rejections by reason | Text2KGBench (9 builds) and the three NBA small-model builds done; the paper's three NBA builds need their staging DBs | `e8_rejections/` |
| E2, E5, E10, E11 | Facts and recounts without new runs | in the notes | `notes/` |
| E1, E9, s0/s3 QA | Guidance-matched baselines; held-out questions; s0/s3 exports | pending | |

## Scripts

`scripts/` has the exact code behind each file: `one_attempt.py` (E3), `score_wukong_run.py` (Table 3 row of a
Wukong build, reusing `paper/uda-nba/nba_quality.py`), `e7_strict_recall.py` (E7, reusing `e1_analysis.py`),
`rejections.py` (E8 from Text2KGBench run records), `rejections_db.sh` (E8 from a staging DB),
`run_e4_mini_r2r3.sh` (E4 builds and QA). Environments: the engine venv for builds; the M1 harness environment
(`paper/uda-nba/m1/README.md`) for QA; pandas < 3 is required by UDA-Bench's evaluator.

## Not in git

The small-model builds (`runs/e4-mini-r{1,2,3}/`: staging DB with raw responses, Neo4j exports; 32 MB each) and the
Kùzu databases of the QA runs are kept outside the repository and shared as a zip on request.
