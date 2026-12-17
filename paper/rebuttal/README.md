# Rebuttal evidence, TheWebConf 2027 submission 4301

Reviews received 15 December 2026; rebuttal window 15–20 December. This folder holds what was computed for the
rebuttal, organized by the experiment labels of the plan (E1–E11). Nothing here changes the engine or the paper's
committed results. Raw builds (staging DBs, exports) are not in git; see "Not in git" at the end.

## Notes

- `notes/comments/<reviewer>.md`: one comment draft per reviewer, each under 5,000 characters (OpenReview's limit),
  for the authors to rewrite in their own words; `[FILL IN]` marks what was not available.
- `notes/rebuttal_draft_en.md`: the long draft (all answers with full numbers), source of the comments above.
- `notes/plan_notes_es.md`: the working notes behind the numbers (Spanish), section per experiment.
- `notes/E11_facts_en.md`: implementation facts checked against the code (`paper-experiments` at `2a94012`),
  with file paths, for the specification questions.
- `notes/E9_preguntas_es.md`: rules for writing the held-out QA questions by hand.

## Results, by experiment

| Label | What | Status | Files |
|---|---|---|---|
| E3 | QA counting only the first Cypher attempt, recounted from the stored traces | done | `e3_one_attempt/one_attempt.txt`, per-question scores `e3_one_attempt/*.json` |
| E4 | NBA build with a smaller model, `gpt-4.1-mini` (model is the only change): Wukong, three builds, and the typed baseline Neo4j GraphRAG +guidance (E1), one build; Table 3 rows and QA | done with gpt-4.1-mini; open-weight model not run (no time) | `e4_small_model/` (Wukong: config, `e4-mini-r*.quality.csv`, `qa/`; baseline: `neo4j_guid_mini/README.md`) |
| E6 | Error breakdown of the three ontology-only Text2KGBench builds | done | `e6_error_breakdown/e6_report_r{1,2,3}_primary.md` |
| E7 | Query-usable recall of LightRAG, GraphRAG and KGGen (three levels) | done | `e7_strict_recall/README.md`, `strict_recall.txt`, `strict_recall_with_kggen.txt` |
| E8 | Validation rejections by reason | done: Text2KGBench (9 builds), NBA small-model builds, and the paper's three NBA builds traced to the final graph | `e8_rejections/README.md` (paper builds), `e8_rejections/*.txt` |
| E5, E11 | Facts and recounts without new runs | in the notes | `notes/` |
| E10 | KARMA and iText2KG as schema-free comparators: KARMA inspected, not runnable as released; iText2KG run as released on the paper's model, stopped after 12 of 216 articles, corpus cost projected (16,250 calls, 27.8M/9.1M tokens, 28 h vs Wukong's 4,447, 6.4M/1.1M, 18 min) | estimate only (decided Dec 17); full run offered upon acceptance | `e10_academic_baselines/README.md`, `itext2kg_pilot/`, `itext2kg_partial/` |
| E1 | Neo4j GraphRAG and LlamaIndex given the XSchema's text (guidance, plus each chunk's article type), three builds each, with QA | done | `e1_guidance/README.md` (results by reviewer question), `e1_guidance/notes.md` (design, text-vs-execution matrix, incidents), `e1_guidance/results/` (Table 3 rows per build, QA per question and summary, paired-test inputs, costs), `e1_guidance/configs/` (effective prompts, frozen hashes) |
| E2 | QA on the five ablation variants (s0–s3 new, s4 submitted), three builds each; same Cypher replayed on s3 and s4 graphs; reconciliation audit (effective policies, edges, splits, wrong values) | done | `e2_ablation/README.md`, `e2_ablation/notes.md`, `e2_ablation/results/` |
| E9 | Held-out QA questions written without the gold tables, the benchmark's questions or the schema | done: 25 questions (selection approved), gold extracted from the articles with verified quotes, QA on Wukong and five typed baselines × 3 builds; gold checked against the benchmark's own tables (two errors found and corrected) | `e9_heldout/results/README.md`, `e9_heldout/gold/`, `selected.md` |
| E5 | The LLM's schema draft vs the paper's schema (draft not built: its examples leaked gold values) | done; author confirmed `workspace/` is the unedited LLM draft | `e5_schema_draft/README.md` |

## Scripts

`scripts/` has the exact code behind each file: `one_attempt.py` (E3), `score_wukong_run.py` (Table 3 row of a
Wukong build, reusing `paper/uda-nba/nba_quality.py`), `e7_strict_recall.py` (E7, reusing `e1_analysis.py`),
`rejections.py` (E8 from Text2KGBench run records), `rejections_db.sh` (E8 from a staging DB),
`run_e4_mini_r2r3.sh` (E4 builds and QA), `e10/` (E10: `itext2kg_build.py`, `itext2kg_partial_summary.py`, `score_untyped_run.py`), `e1/` (E1: `guidance.py` renders the XSchema text, `neo4j_guided_build.py`
and `llamaindex_guided_build.py` wrap the unchanged `paper/uda-nba/baselines/*_build.py`, `quality.py` runs
`nba_quality.py` with the new builds, `run_e1.sh` / `recover_e1.sh` the builds and QA), `e2/` (E2: `qa_variant.py` wraps `m1/sys_wukong.py`, `run_e2.sh`,
`quality.py`, `reconciliation_audit.py`, `replay.py`, `qa_analysis.py`), `e8_paper_builds.py` (E8 on the paper's NBA builds, tracing
every rejection to the final graph), `e4/` (E4 baseline: `run_e4_neo4j_guid_mini.sh`, `quality_mini.py`; the E1 builder
takes `--model`), `e9/` (E9: `gold_extract.py`, `build_gold.py`, `gold_crosscheck.py`, `run_e9.sh`, `analysis.py`, `injected.py`). Environments: the engine venv for builds; the M1 harness environment
(`paper/uda-nba/m1/README.md`) for QA; pandas < 3 is required by UDA-Bench's evaluator.

## Not in git

The small-model builds (`runs/e4-mini-r{1,2,3}/`: staging DB with raw responses, Neo4j exports; 32 MB each) and the
Kùzu databases of the QA runs are kept outside the repository and shared as a zip on request. The same goes for E1's six builds
(`paper/uda-nba/runs/{neo4j-graphrag,llamaindex}-guid-s5-r{1,2,3}/`, about 40 MB each, with every request logged) and their
QA answers (`runs/m1-root/work/answers/*_guid_s5_r*`, up to 1.3 GB per Neo4j build).
Also outside: the E4 baseline build (`runs/neo4j-graphrag-guid-mini-r1/`) and its answers, and E9's M1 root
(`runs/e9/`: answers up to 65 MB in all, Kùzu loads; the gold and every final query are in `e9_heldout/`).
