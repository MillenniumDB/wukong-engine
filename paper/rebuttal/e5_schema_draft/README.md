# E5 — The LLM's schema draft versus the paper's schema (P7tZ Q3, dqEG Q1)

Decision (as recommended in `notes/plan_notes_es.md` §5): the uncorrected draft is **not** built; its field examples
were values from the gold (e.g. LeBron James's birth date, Jeanie Buss, Denver), so any run of it would be
contaminated. The answer is the comparison below, with E4 for the weaker-model side of dqEG Q1.

**Author confirmation (Juan, 2026-12-16):** `paper/uda-nba/workspace/knowledge_model.json` is the schema as the
LLM drafted it (no human edits).

Field-by-field diff, `workspace/` (draft) against `workspace-x6-s5/` (the paper's NBA schema, s4), from the notes
(15 December):
- identical: every description and instruction, regex, required field, identity and merge policy, extraction
  context and domain;
- changed: the examples of 9 fields, replaced because the draft's examples were gold values; the Team.team_name
  instruction changed only in the example it cites;
- added: the field `Player.current_team`. In the draft the current team exists only as a PlaysFor edge with tenure
  `latest`, decided per chunk; as a field of the player it is read from the player's own article. This is a
  modelling correction (current-team precision 46% with the edge alone, 90% with the field, `runs/x6/summary.csv`).

So the human revision changed no definition: it removed examples that leaked gold answers and added one field.
Coverage under the E1 protocol is the same for the draft and the corrected schemas (table in the notes, §5).
