# E8 — Validation rejections

Text2KGBench, the small-model NBA builds and the older shared build: see `notes/plan_notes_es.md` §E8 and the
`*.txt` files here. This README covers the **paper's three NBA builds** (`runs/x6-s5-r{1,2,3}`, the s4 of the paper),
`nba_luna_paper_builds.txt`, made by `../scripts/e8_paper_builds.py` from each build's staging DB: every rejection is
traced through the raw model response stored with its job (`extraction_jobs.raw_response`, `entity_id_mapping`) to the
final graph.

| Build | Entity obs. accepted | Rel. obs. accepted | PlaysFor, no tenure | PlaysFor, wrong endpoint types | Owner, empty | Owner birth date, format |
|---|---:|---:|---:|---:|---:|---:|
| r1 | 13,894 | 5,291 | 40 | 3 | 2 | 1 |
| r2 | 13,866 | 5,145 | 26 | 4 | 5 | 1 |
| r3 | 13,864 | 5,125 | 31 | 8 | 3 | 1 |

What was rejected, traced:
- **PlaysFor without tenure** (the relationship's primary key, required): 0.5–0.8% of relationship observations.
  17 / 7 / 12 of the rejected (player, team) pairs are still in the graph from another observation with a tenure.
  The other 23 / 19 / 19 are roster mentions in a team article (e.g. the 1990s Bulls listed in the Chicago Bulls
  article; all 40 / 26 / 31 rejections come from team-article chunks) for which the model gave no tenure. None is the gold's player-team fact (UDA-Bench's
  gold keeps one team per player, the current or last one), so Table 3's relation recall is unaffected; they are lost
  facts outside the gold.
- **Wrong endpoint types** (e.g. City→Team, Player→City for PlaysFor): typed-endpoint validation.
- **Owner with a missing name**: in every case an object with no field at all (the model emitted an empty Owner in a
  chunk with no owner); nothing lost.
- **Owner birth date failing the date regex**: '1964/1' (Joseph Tsai, r1) and '1957' (Tilman Fertitta, r2, r3): the
  article gives only a month or year, which the YYYY/M/D format cannot hold; the field stays empty.

So validation removes 37–46 observations per build. The losses that are facts are roster stints without the tenure the
schema requires, all outside the gold.
