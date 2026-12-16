# E4, typed baseline with the small model: Neo4j GraphRAG +guidance, gpt-4.1-mini (one build)

E1's guided Neo4j GraphRAG (`../../scripts/e1/neo4j_guided_build.py`, frozen prompts and guidance, hash unchanged)
with only the extraction model changed to `gpt-4.1-mini` (`--model gpt-4.1-mini`; no reasoning effort, as the model
has none). One full build, `runs/neo4j-graphrag-guid-mini-r1`: 216 documents, 0 failed chunks, 2,268 nodes
(`build_meta.json`); about $1. Script: `../../scripts/e4/run_e4_neo4j_guid_mini.sh`; Table 3 metrics with the
submitted scorer: `../../scripts/e4/quality_mini.py` → `runs.csv`, `summary.csv`. QA: unchanged M1 harness and agent
(gpt-5.6-luna) → `qa/` (per-question scores; every attempt's Cypher and row counts; the answers themselves, 200 MB
of duplicated join rows, stay in `runs/m1-root/work/answers/neo4j_guid_mini_r1`).

| Extraction model | System | Entity F1 | Relation F1 | Attr. F1 | SV F1 | Value conf. | QA F1 |
|---|---|---:|---:|---:|---:|---:|---:|
| gpt-5.6-luna (E1, 3 builds) | Wukong | 97.6 | 91.9 | 94.3 | 83.6 | 100 | .445 |
| | Neo4j +guidance | 97.0 | 94.5 | 92.7 | 72.5 | 100 | .323 |
| gpt-4.1-mini | Wukong (3 builds, `../e4-mini-r*`) | 94.3 | 88.6 | 93.9 | 63.5 | 100 | .508 |
| | Neo4j +guidance (1 build) | 83.8 | 80.6 | 79.9 | 63.8 | 99.8 | .305 |

QA, paired (`qa_paired.txt`): Wukong mini minus Neo4j +guidance mini +0.203 [+0.159, +0.249], 84/6/11 (n=101).

With the weaker model the guided baseline loses 13–14 points of entity, relation and attribute F1; Wukong loses 0.4–3.3
(both lose single-valued F1, ~20 and ~9 points). Limitation: one baseline build (the three luna builds of E1 varied by at most
1.4 points of entity, relation or attribute F1).
