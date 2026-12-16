# E2 — QA on the five ablation variants; reconciliation audit

Status: complete, 3 builds per variant (2026-12-16).
New QA for s0–s3; s4 is the submitted QA. Design, effective policies, incidents: `notes.md`. Code: `../scripts/e2/`.

## dqEG / a5f6 — Which schema components improve downstream QA?

**QA (M1 macro F1, mean over builds; `results/qa_variants_runs.csv`, `results/qa_analysis.txt`).**

| Variant | Builds | Select | Filter | Agg | Join | Mixed | All (range) |
|---|---:|---:|---:|---:|---:|---:|---:|
| s0 core | 3 | .03 | .09 | .28 | .01 | .12 | .097 (.088–.102) |
| s1 +bindings | 3 | .29 | .17 | .36 | .05 | .13 | .174 (.172–.179) |
| s2 +guidance | 3 | .45 | .36 | .87 | .07 | .38 | .385 (.354–.413) |
| s3 +validation | 3 | .42 | .34 | .81 | .08 | .34 | .358 (.355–.360) |
| s4 full | 3 | .51 | .42 | .80 | .29 | .41 | .445 (.434–.461) |

**Paired deltas** (per question, mean over builds; 95% bootstrap CI; W/T/L; `results/qa_variant_deltas.csv`):

| Step | All | Largest class effect |
|---|---|---|
| s1−s0 | +0.077 [+0.050, +0.105], 56/32/13 | Select +0.26, Filter +0.08, Join +0.05 |
| s2−s1 | +0.211 [+0.161, +0.264], 74/15/12 | Agg +0.51, Mixed +0.25, Filter +0.19 |
| s3−s2 | −0.027 [−0.052, −0.005], 29/21/51 | small losses across Select/Filter |
| s4−s3 | +0.087 [+0.053, +0.123], 58/28/15 | Join +0.21 [+0.13, +0.29], 12/0/1 |

**Graph quality (Table 3 metrics, mean of 3 builds; `results/graph_quality_runs.csv`).** Conformance is measured
against the full schema. Current team: from the Player.current_team field in s4, from PlaysFor edges marked latest
in s0–s3.

| Variant | Entity F1 | Relation F1 (P / R) | Attr. F1 | SV F1 | Value conf. | Attr. recall exact / lenient | Splits | Edges |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| s0 | 84.8 | 9.8 (5.2 / 89.1) | 85.6 | 53.3 | 72.6 | 47.0 / 79.9 | 62.3 | 8,919 |
| s1 | 88.5 | 24.0 (13.8 / 91.6) | 90.0 | 50.8 | 84.4 | 48.9 / 83.9 | 46.7 | 6,809 |
| s2 | 97.3 | 23.4 (13.4 / 93.1) | 93.8 | 67.4 | 99.8 | 90.2 / 90.5 | 9.0 | 5,905 |
| s3 | 97.8 | 22.8 (13.0 / 91.6) | 94.4 | 63.8 | 100 | 91.1 / 91.1 | 7.7 | 5,149 |
| s4 | 97.6 | 91.9 (91.7 / 92.1) | 94.3 | 83.6 | 100 | 91.2 / 91.2 | 8.0 | 3,212 |

The s4 rows equal the submitted Wukong rows of Table 3. Relation recall is flat (89–93%) across variants; relation
precision is low in s0–s3 because the one-to-one scoring counts every repeated edge between the same entities.

## a5f6 — Does explicit reconciliation matter beyond reducing graph size? (s3 vs s4)

**Answer.** Yes for QA, and the effect is in the graph, not in the agent's queries: the same queries score about
+0.08 higher on s4's graph than on s3's, which is the whole s4−s3 difference; most of it is Join.

- **Same Cypher on both graphs** (`results/qa_replay.csv`; build index matched; queries that do not run on the other
  graph excluded: 8–10 of s4's per build read Player.current_team, which s3 lacks; all of s3's run on s4):
  s4's queries: own graph .476, on s3's graph .398, +0.078 [+0.053, +0.105], 57/35/2 (n=94). s3's queries: own graph
  .374, on s4's graph .458, −0.084 [−0.110, −0.061], 2/34/65 (n=101). Join: ±0.20 in both directions (12/0/0, 0/1/12).
- **Mechanism.** On s3's graph the same queries return more rows (Join median 828 vs 98; 341,207 exact duplicate rows
  over the replayed Join answers vs 0 on s4). 29 of the 35 improved Join answers had duplicates on s3. For Filter, 39
  of 79 improved answers had duplicates; the rest return different rows, as s3 and s4 are independent builds.
- **Edges** (`results/reconciliation_audit.txt`). Applying s4's identity policies to each s3 graph gives 3,336 edges
  on average, against s4's 3,284; distinct endpoint pairs are the same (PlaysFor ~2,700, LocatedIn ~55, Owns ~130).
  The 5,149 → 3,212 drop is repeated observations of the same facts (up to 42 copies of one edge), not lost facts.
  PlaysFor deduplicates on tenure, so a pair observed as both latest and earlier keeps both edges (~390 pairs per s4
  build).
- **Split entities 8 → 8.** Entity identity is the same in s3 and s4 (normalized primary key, exact match). The splits
  are name variants it cannot merge in either: legal vs common names (Joseph Chung-Hsin Tsai / Joseph Tsai, Jerry
  Michael Reinsdorf / Jerry Reinsdorf) and spelling (Michael Carter Williams / Carter-Williams); which entities split
  varies by build.
- **Wrong values 19 → 21.** Per build: s3 18, 21, 18; s4 20, 21, 22. All are document-level attributes with one
  observation per entity, so merge policy cannot change them (no Owns `since_year` value is wrong in either). Of the
  cells wrong in every build of a variant, 12 are shared; each of the 6 that differ is also right in some build of the
  other variant: variation between independent builds.

## Limitations

- s0 answers contain up to 6M rows (join #19: repeated edges multiplied); scored on all rows, as submitted.
- s3 and s4 are independent extraction runs, not one extraction reconciled two ways; the replay separates graph from
  query generation, not reconciliation from extraction variation. A replay of reconciliation over stored
  observations (plan item, optional) was not attempted.
- One extraction model; one QA agent.
