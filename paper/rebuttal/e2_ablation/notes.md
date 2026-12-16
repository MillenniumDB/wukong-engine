# E2 notes: design, effective policies, runs, incidents

Variants are the paper's: s0 core, s1 +bindings, s2 +guidance, s3 +validation, s4 full schema. Repository builds:
s0–s3 = `paper/uda-nba/runs/x6-s{0..3}-r{1,2,3}`, s4 = `runs/x6-s5-r{1,2,3}` (the paper's NBA builds). All
built with engine commit `baeeb13`, `x6-config.toml` (gpt-5.6-luna, reasoning low); `src/` has not changed since.
Scripts in `paper/rebuttal/scripts/e2/`, run from `paper/uda-nba/`.

## QA protocol

- Agent, prompt, model, 101 questions, 4 attempts, answer normalization and scorer: the submitted M1 harness
  (`paper/uda-nba/m1/sys_wukong.py`, `score.py`), unchanged, `--today 2026-10-14`. s4 reuses the submitted QA
  (`wukong_s5_r{1,2,3}`): same exports, and `m1/` has not changed since it was run (52d1065).
- Each build's agent sees the graph schema derived from that build's own `knowledge_model.json` (types, field and
  relationship descriptions, relationship-field options), never its extraction instructions or gold answers.
- s0 has no article-level provenance (its core binding extracts at chunk level only: 0 of its ~21k ExtractedFrom
  links point to a whole document), so the line telling the agent that ExtractedFrom marks an article's subject is
  left out for s0 (author decision, 2026-12-16). s1–s4 have 214 such links and get the text unchanged.
- Kuzu import: every COPY with `auto_detect=false` (standard CSV quoting). Kuzu 0.11 otherwise guesses the dialect
  from the first rows; in s1 r3 the only quoted value (free-text tenure `"1999–2004, 2005–2011"`, s1 has no
  options) comes after 2,687 unquoted rows and the load failed. A wrong guess fails loudly, so earlier loads were
  unaffected; all 12 builds were reloaded with the explicit setting.
- Multiplicity: after each load, the Kuzu row count of every node and relationship table equals the export CSV
  (`runs/m1-root/work/e2_meta/abl_*.json`); nothing is deduplicated on import, so s0–s3's repeated edges reach the
  queries.

## Effective reconciliation policies (code at `baeeb13`)

- Schema defaults (`src/wukong_engine/infrastructure/definitions/knowledge/schemas/entity_type.py`,
  `relationship_type.py`): entity `deduplication = PRIMARY_KEY`, relationship `deduplication = PRIMARY_KEY`,
  `default_merge_strategy = KEEP` for both.
- Implemented entity identity policies: only `PRIMARY_KEY` (normalized key, exact match)
  (`core/knowledge/model/values/identity_policy.py`). Relationship policies: `NONE`, `ENDPOINTS`, `PRIMARY_KEY`
  (key + same endpoints).
- Merge strategies (`core/knowledge/model/values/merge_strategy.py`, applied in `services/entity_merger.py` and
  `relationship_merger.py`): `keep`, `replace`, `longest`, `shortest`; when one side is null the other is kept
  whatever the strategy; length ties keep the existing value. `keep`/`replace` depend on processing order.
- Per variant: s0–s3 set every relationship to `none` (never deduplicated); entities use the default
  (primary key, keep). s4 sets PlaysFor to `primary_key` with key `tenure` (one edge per player, team, tenure),
  LocatedIn and Owns to `endpoints`, and `name: longest` for Player and Owner; it also has the Player.current_team
  field. Entity identity is the same in s3 and s4.

## Runs

- `scripts/e2/run_e2.sh` → `abl_s{0..3}_r{1,2,3}` (logs `runs/m1-root/abl_*.log`), then `m1/score.py` per system.
- `scripts/e2/replay.py` → `replay_s4q_on_s3_rN`, `replay_s3q_on_s4_rN` (the final query of each answer run on the
  other graph of the same build index; incompatible queries in `runs/m1-root/work/replay_incompatible/`).
- `scripts/e2/quality.py` (Table 3 metrics; the current team is scored from the Player.current_team field when the
  variant has it, s4, and from PlaysFor edges marked latest otherwise, the scorer's rule for graphs without the
  field), `scripts/e2/reconciliation_audit.py`, `scripts/e2/qa_analysis.py`.

## Incidents

- 2026-12-16 10:44: network outage; five QA runs stopped with `APIConnectionError` and were resumed (answers are
  written only when complete; the interrupted question's partial calls are in its usage log). The resumed script
  overwrote the per-run logs of the first attempt.
- s1 r3 Kuzu load failure: see "Kuzu import" above.
- Scoring s0: join question #19 returns 5.1–6.0M rows on each s0 graph (repeated PlaysFor × LocatedIn × Owns edges);
  three parallel scorings ran out of memory (5.5 GB each, swap full) and were rerun one at a time. Scores are on all
  rows, as in the submitted protocol.
