# E1 notes: design, matrix, runs, incidents

Paths: scripts in `paper/rebuttal/scripts/e1/`, outputs in `paper/rebuttal/e1_guidance/`, builds in
`paper/uda-nba/runs/{neo4j-graphrag,llamaindex}-guid-s5-r{1,2,3}` (not in git). Run from `paper/uda-nba/`. The submitted
artifacts (`runs/*-s5-r*`, `runs/quality`, `report/`, committed M1 results) were only read. The runs were made with the
scripts at `paper/uda-nba/rebuttal/e1/` (uncommitted); when moved here on 2026-12-16 only their path lines changed
(`UDA`, `OUT`, `cd`, usage lines); `guidance.py` is byte-identical to the frozen pilot hash.

## E1 — guidance-matched typed baselines

**Reproduction.** `scripts/e1/quality.py --repro` reruns the submitted scorer on the stored graphs:
`runs.csv`, `summary.csv` and the LaTeX table are byte-identical to `runs/quality/` and `report/nba_quality_table.tex`.

**Design (decided by the authors, 2026-12-15).**
- One renderer, `scripts/e1/guidance.py`, turns `workspace-x6-s5/knowledge_model.json` into text. Nothing outside the
  XSchema is added (no gold-specific hints).
- Neo4j GraphRAG 1.22.0: field guidance in `PropertyType.description`, relation instructions in
  `RelationshipType.description`, a per-article block inserted into the stock `ERExtractionTemplate` after `{schema}`.
- LlamaIndex 0.14.25: native slots unchanged; per-article block with an explicit type→field mapping and the full
  field guidance, as a `{guidance}` variable added to the stock extraction prompt.
- Both are told the article type (player/team/city/owner) of each chunk, so the binding information of the XSchema
  (which types and fields to extract in which collection, at document or passage level) is given as text.
- Unchanged: corpus, chunking, extraction model (gpt-5.6-luna, reasoning low), structured output, pruning,
  resolution/merge, graph export, M1 agent and scoring. No enforcement is added.
- Builders wrap the submitted `baselines/*_build.py` (imported unchanged). Frozen script hashes:
  `e1_guidance/configs/pilot_hashes.json`; effective prompts and responses: `e1_guidance/configs/effective_prompts/`.

**Text provided vs execution (Table 8-style).** "text" = stated in the prompt/descriptions only; "native" = the
tool executes it; "—" = not available.

| XSchema component | Wukong | Neo4j +guid | LlamaIndex +guid | OntoGPT (submitted) |
|---|---|---|---|---|
| Types, endpoints | executed | native (pruning) | native (pruning) | native (LinkML classes/slots) |
| Field descriptions | prompt | text | text | prompt (`description`) |
| Domain, type descriptions, instructions, examples | prompt | text | text | **not in prompt**: OntoGPT 1.2.0 drops `prompt` annotations (bug); class/schema descriptions and `examples` are never read |
| Field scoped to its type | executed | native (per-type properties) | text only (flat property union; values on wrong types observed in pilot) | native |
| Allowed values (options) | validated | text | text | enum range, in prompt as `Must be one of`; enforced after parsing: a value matching no permissible value (case-insensitive) is set to null (`spires_engine.py` `ground_annotation_object`) |
| Regex / format | validated | text | text | not in prompt; enforcement off (on: 0/8 pilot docs survived) |
| Required fields | validated | KEY/EXISTENCE constraints (native) | text | pydantic `required` (native) |
| Article type / bindings (collection, document vs passage) | executed | text (article type told) | text (article type told) | native: one root class per article type, whole document per call |
| Field applicability (document-only fields) | executed | text | text | structural (attributes on the article root class) |
| Entity identity / dedup | primary key + policies | exact `name` match, first value wins | name-only id, later mention overwrites properties | no annotators, so every mention gets `AUTO:<url-quoted exact text>` (`knowledge_engine.py` `normalize_named_entity`): identity is the exact surface string, case-sensitive, not typed; our export keeps the first value of each attribute (`baselines/ontogpt_build.py` `add_node`, `setdefault`) |
| Field merge strategies | executed | — | — | — |

**Pilot (8 docs, 2026-12-15).** 0 failed chunks, all structured outputs parse; constrained values 100% valid in both
(original 73–75%); `tenure` only latest/earlier (original 7–16 free-form variants). Input tokens +40% (Neo4j),
+26% (LlamaIndex). LlamaIndex loses subject attributes the model did extract because a later property-less mention
overwrites the node (native store behaviour, unchanged). Script: `scripts/e1/pilot_compare.py`.

**Full runs.** `scripts/e1/run_e1.sh` (log `paper/uda-nba/runs/run_e1.out`): builds `runs/{neo4j-graphrag,llamaindex}-guid-s5-r{1,2,3}`,
fails a build with any failed chunk, then M1 QA `sys_typed.py <tool> --name <tool>_guid_s5_rN --today 2026-10-14`.

**Incidents.** 2026-12-15 21:16:38–21:21:42 clamshell sleep (pmset) during r1: wall times of
`neo4j-graphrag-guid-s5-r1` and `llamaindex-guid-s5-r1` are invalid and excluded; extraction unaffected unless a
chunk failure is recorded in meta.json (the run script stops QA for any build with failed chunks).

**Completion (2026-12-16).** `run_e1.sh` then `recover_e1.sh` (neo4j r2: team/10 timed out → re-extracted from cache,
first pass kept as meta.first-pass.json / team_10.first-pass.json; llamaindex r2: 3 provider-blocked chunks kept as
failures; neo4j r3 QA killed at 78/101, resumed). Scored with `m1/score.py` (new files only; `table.py` not run, it would
overwrite the submitted table); paired deltas with `m1/paired.py --scores ../rebuttal/e1_guidance/results/m1_scores`. Results:
`e1_guidance/results/{graph_quality,qa_summary,qa_summary_runs,qa_per_question,costs}.csv`, `e1_guidance/results/quality/e1/`.
