# E9 results — held-out questions (25), QA on the existing graphs

Status: done 2026-12-16. Questions: `../selected.md` (approved by the authors as proposed, frozen before any run).
Gold: `../gold/`. Code: `../../scripts/e9/`. Cost: gold extraction $0.49, QA $0.88.

## How the gold was made

- `gold_extract.py`: one call per article (216; gpt-5.6-luna, reasoning low, strict JSON schema) asking for the facts
  the 25 questions need (`FACTS` in the script: e.g. team home arena, conference, championship years; city census
  year; owner business, net worth, WNBA team; player draft round, NBA teams, Bucks/Warriors years), each with a
  verbatim quote. The extractor saw only the article and the fact definitions: not the questions, the benchmark's
  gold, the schema or any graph. Raw replies with quotes: `../gold/extraction_raw/`.
- `build_gold.py`: a fact is kept if its quote occurs in the article, or else its value does (list items, digits; a
  year may lie in a stated span 'from 1959 to 1966'; tenure spans by their years); 'no' answers need no quote; the
  player's team count is the length of the checked team list; a missing draft round is derived from the pick for
  drafts from 2004 on. Per fact: `../gold/gold_report.txt` (37 facts kept by value, 25 of them player team lists; none dropped;
  27 rounds derived). Names: the benchmark's own entity names, so answers map to documents as in M1.
- 25 SQL queries over the new tables (`build_gold.py`, `QUERIES`) and M1-format `queries.json`/`questions.json`.
  Harness oracle (`m1/oracle.py`, gold answers fed back through the harness): macro F1 1.000 on all 25
  (`../gold/oracle_summary.json`).
- Two adaptations of the approved wording: **h15** scores the owners and their WNBA team, not the count (a count
  without GROUP BY has no key the evaluator can align on; the count is the number of rows); **h24** is read as the
  city-team pair(s) with the most championships among cities above one million.
- **To do by the authors:** hand-check a sample of `../gold/*.csv` against the articles (protocol step 2).

## QA

Unchanged M1 harness, agent and evaluator (deterministic matching), `--today 2026-10-14`, on the existing graphs:
Wukong s4 and the typed baselines, three builds each (`run_e9.sh`). Scores per answer: `scores/`; final Cypher of every
attempt and row counts: `final_queries/`. Analysis: `analysis.txt`, `e9_runs.csv`, `e9_paired.csv`,
`e9_per_question.csv` (with whether the submitted schema can express each question).

| System (3 builds) | All 25 | Expressible: full (4) | partial (11) | none (10) | Graph-only sensitivity |
|---|---:|---:|---:|---:|---:|
| Wukong | .493 | .395 | .506 | .516 | .278 |
| OntoGPT | .428 | .255 | .453 | .470 | .222 |
| Neo4j +guidance | .266 | .208 | .212 | .348 | .185 |
| Neo4j | .220 | .006 | .125 | .410 | .117 |
| LlamaIndex +guidance | .210 | .015 | .141 | .364 | .103 |
| LlamaIndex | .185 | .005 | .084 | .369 | .105 |

Paired, Wukong minus each (25 questions, per-question mean over builds, 95% bootstrap CI, W/T/L):
OntoGPT +0.064 [+0.007, +0.126] 17/3/5; Neo4j +guidance +0.227 [+0.156, +0.298] 20/5/0; Neo4j +0.273 [+0.175,
+0.375] 20/4/1; LlamaIndex +guidance +0.283 [+0.176, +0.390] 18/5/2; LlamaIndex +0.307 [+0.207, +0.409] 21/3/1.

**Caveat: the agent answers from its own knowledge when the graph lacks a fact.** On questions the schema cannot
express, the agent often writes the values into the query (`CASE t.team_name WHEN 'Atlanta Hawks' THEN 'State Farm
Arena' ...`, or a literal list of Eastern teams), so those scores measure the agent's background knowledge applied
to the graph's entity list (duplicates and wrong entities still cost). `injected.py` flags answers whose final
query writes two or more literal values (`injected_values.txt`): 4–9 of 25 answers per run here, against 1–11 of 101
in the submitted M1 runs (`injected_values_submitted_m1.txt`; the heuristic also flags legitimate value mappings, and
misses literal name lists). **Graph-only sensitivity** (`analysis_graph_only.txt`, `graph_only/`): flagged answers
scored 0. Wukong minus: OntoGPT +0.056 [−0.010, +0.125]; Neo4j +guidance +0.092 [−0.048, +0.210]; Neo4j +0.161
[+0.018, +0.294]; LlamaIndex +0.173 [+0.030, +0.307]; LlamaIndex +guidance +0.175 [+0.051, +0.292].

Reading: on questions written without the schema, Wukong's graph remains the most useful, with the largest margins
where the schema expresses the question fully or partly; against OntoGPT and Neo4j +guidance the graph-only
margins are positive but their intervals include 0.

## Incidents

- e9_ontogpt_r1: the first run crashed (segmentation fault in the Kuzu process) after one answer, and again on a
  rerun with `--reload`; a rerun without reload resumed and completed all 25 (`../../uda-nba/runs/e9/m1-root/
  e9_ontogpt_r1.retry.log`, not in git).
