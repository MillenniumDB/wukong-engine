# E1 — guidance-matched Neo4j GraphRAG and LlamaIndex

Status: complete, new results, 3 builds per configuration (2026-12-15/16). Design, text-vs-execution matrix and
incidents: `notes.md`. Code: `../scripts/e1/`.

## a5f6 — Does the NBA comparison confound the pipeline with access to extra instructions and examples? (E1)

**Answer.** Partly yes. Given the XSchema's text (domain, instructions, examples, allowed values, regexes,
applicability, and, by author decision, the article type of each chunk), Neo4j GraphRAG closes most of the graph-quality
gap and about 60% of the QA gap; it matches or exceeds Wukong on entity and relation F1. Wukong keeps a clear
lead on single-valued relations (current team) and on QA (+0.12 macro F1, CI [+0.08, +0.16]). LlamaIndex
improves on entities, relations, conformance and QA, but its attribute F1 drops, because its store
overwrites a node's properties with every later mention of the same name (native behaviour, unchanged).

**Setup.** Same corpus, chunking, model (gpt-5.6-luna, low), structured output, pruning, resolution, export, Cypher
agent (101 questions, 4 attempts) and scorers as the submission. Only the prompt text and descriptions change; nothing
is enforced. Guidance rendered by one script from the submitted XSchema; effective prompts saved
(`configs/effective_prompts/`), frozen before the full runs (`configs/pilot_hashes.json`). Reproduction check:
Table 3 and the submitted M1 scores reproduce exactly from stored artifacts.

**Graph quality (Table 3 metrics, mean of 3 builds; `results/graph_quality.csv`).** F1 / conformance in %.

| System | Entity | Relation | Attribute | SV relation | Edge conf. | Value conf. | Attr. recall exact / lenient | Split entities |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Wukong | 97.6 | 91.9 | 94.3 | 83.6 | 100 | 100 | 91.2 / 91.2 | 8.0 |
| Neo4j GraphRAG | 88.1 | 87.8 | 90.8 | 68.5 | 100 | 66.4 | 62.8 / 85.6 | 50.7 |
| Neo4j GraphRAG +guidance | 97.0 | 94.5 | 92.7 | 72.5 | 100 | 100 | 88.3 / 88.3 | 8.7 |
| LlamaIndex | 94.7 | 94.6 | 51.3 | 60.9 | 98.9 | 66.7 | 24.6 / 35.0 | 20.7 |
| LlamaIndex +guidance | 98.5 | 97.1 | 45.8 | 46.5 | 99.4 | 99.9 | 30.1 / 30.1 | 4.7 |
| OntoGPT (submitted) | 87.6 | 85.8 | 86.5 | 80.5 | 99.7 | 91.6 | 65.4 / 81.1 | 55.7 |

Ranges over builds (attribute / relation / SV F1): Neo4j +guid 92.2–93.6 / 93.7–95.1 / 70.1–74.3; LlamaIndex +guid
44.7–46.9 / 97.0–97.4 / 43.5–49.3. Value conformance of Neo4j/LlamaIndex was measured on prompt-only compliance
(no validation in their pipelines). Current-team precision: Wukong 90.3, Neo4j +guid 85.7 (74.0), LlamaIndex +guid
68.0 (67.7).

**QA (M1 macro F1, mean of 3 builds; `results/qa_summary.csv`, per question `results/qa_per_question.csv`).**

| System | Select | Filter | Agg | Join | Mixed | All (range) | Unparsed answers |
|---|---:|---:|---:|---:|---:|---:|---:|
| Wukong | .51 | .42 | .80 | .29 | .41 | .445 (.434–.460) | 4.3 |
| Neo4j GraphRAG | .06 | .12 | .40 | .02 | .14 | .134 (.112–.149) | 26.3 |
| Neo4j GraphRAG +guidance | .08 | .32 | .84 | .09 | .32 | .323 (.312–.338) | 4.0 |
| LlamaIndex | .06 | .07 | .42 | .02 | .08 | .096 (.085–.113) | 20.0 |
| LlamaIndex +guidance | .11 | .18 | .56 | .05 | .26 | .211 (.202–.218) | 3.0 |
| OntoGPT (submitted) | .65 | .33 | .37 | .21 | .32 | .341 (.340–.342) | 29.7 |

Paired per-question differences (question score = mean over 3 builds; 5,000 bootstrap resamples; `m1/paired.py`):

| Comparison | Mean ΔF1 [95% CI] | W / T / L |
|---|---|---|
| Wukong − Neo4j +guid | +0.12 [+0.08, +0.16] | 74 / 12 / 15 |
| Wukong − LlamaIndex +guid | +0.23 [+0.18, +0.28] | 81 / 6 / 14 |
| Neo4j +guid − Neo4j | +0.19 [+0.15, +0.23] | 80 / 17 / 4 |
| LlamaIndex +guid − LlamaIndex | +0.11 [+0.08, +0.15] | 72 / 13 / 16 |
| Neo4j +guid − OntoGPT | −0.02 [−0.09, +0.05] | 44 / 6 / 51 |
| (submitted) Wukong − Neo4j / − LlamaIndex / − OntoGPT | +0.31 / +0.35 / +0.10 | |

**Cost (`results/costs.csv`, per build).** Neo4j +guid: 2,044 calls, 8.6M input tokens (+40% vs 6.2M), 0.57M
output (−37%). LlamaIndex +guid: 2,295 calls, 7.8M input (+35%), 1.13M output (−15%). Wukong: 4,446 calls, 6.4M input,
0.40M output. Failed units: Neo4j +guid r2 one timed-out chunk, re-extracted (document cache); LlamaIndex +guid r2
3/2,295 chunks rejected by the provider's safety filter (`pc_blocked`), kept as failures; same chunks succeeded in r1/r3.

**Limitations.**
- The baselines were also told each chunk's article type, which conveys the XSchema's binding information as text.
  The comparison is information-matched on text, not on execution (matrix in `notes.md`).
- One extraction model; three builds per configuration; QA agent unchanged.
- The gap that remains is evidence for the combined execution/specification design, not for any single component.

## Unexpected or negative outcomes
- Neo4j +guidance exceeds Wukong on relation F1 (94.5 vs 91.9) and nearly matches it on entities and splits.
- LlamaIndex +guidance loses attribute F1 (51.3 → 45.8) and single-valued relation F1 (60.9 → 46.5). Pilot trace: the
  model extracts the subject's attributes, then a later property-less mention of the same name overwrites the node.
- The rebuttal plan's assumption that OntoGPT "already receives most of the linguistic guidance" does not hold:
  OntoGPT 1.2.0 drops `prompt` annotations; only field descriptions and enum lists reach its prompt.
- Neo4j +guidance reaches OntoGPT's QA level (difference −0.02, CI includes 0).
