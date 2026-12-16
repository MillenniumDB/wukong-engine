# E7 — Query-usable recall of the schema-free graphs

`strict_recall.txt`: LightRAG and GraphRAG (computed on the share). `strict_recall_with_kggen.txt`: the same script
(`../scripts/e7_strict_recall.py`, now also reading KGGen's untyped triples when `kggen-full` is present) run on the
repo's own `runs/` and `data/`; its LightRAG and GraphRAG rows are identical to `strict_recall.txt`.

Attribute recall over the 955 non-empty gold values (level 1, a typed field, is 0 for all three by construction):

| System | Nodes | Edges | Any written form (paper's criterion) | Gold's own form |
|---|---:|---:|---:|---:|
| LightRAG | 34,162 | 44,040 | 714 (0.75) | 469 (0.49) |
| GraphRAG | 37,917 | 53,891 | 729 (0.76) | 477 (0.50) |
| KGGen | 21,429 | 20,475 | 488 (0.51) | 342 (0.36) |

KGGen keeps a value only as a triple's subject or object string, so a value must have been extracted as an entity;
birth dates, positions, draft picks and award counts are mostly lost (0/141, 3/76, 1/107 in the gold's form).
