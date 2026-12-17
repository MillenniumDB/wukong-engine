# E10 — KARMA and iText2KG (a5f6 W3/Q4)

Status (2026-12-17): KARMA inspected, not runnable as released (`KARMA_inspection.md`). iText2KG run as released
on the paper's model: pilot on three articles (`itext2kg_pilot/`), then the full build, **stopped after 12 of the 216
articles** because of what the corpus would cost (`itext2kg_partial/`, next section). Decided by the authors on
Dec 17: the rebuttal reports the estimate; the full run is offered upon acceptance.

Neither tool takes a target schema: iText2KG extracts entities (name, LLM label) and relations (LLM predicate) per
section and merges them by embedding similarity (cosine, threshold 0.7); KARMA's released code fixes biomedical types.
They are therefore compared as schema-free builders, next to LightRAG, GraphRAG and KGGen, with the schema-free
columns of Table 3, the Appendix-B coverage and the three-level attribute recall (E7).

## iText2KG, how it was run

See `itext2kg_pilot/mapping.md` (the decisions) and `../scripts/e10/itext2kg_build.py` (the builder; the tool is
imported unchanged, version 1.1.0 = GitHub 840aba2). In short: one section per ~800 tokens at paragraph boundaries,
no overlap; incremental build one document at a time in corpus order; thresholds 0.7/0.7 (the tool's defaults);
gpt-5.6-luna at low effort through LangChain, structured output as response_format json_schema because the API
refuses function calling with a reasoning effort for this model; text-embedding-3-small; per-document provenance
reconstructed from the graph difference, since the tool keeps none.

Pilot (3 player articles): 17 LLM calls, 23k input / 11k output tokens, 165 embedding calls, 95 entities, 135
relations, 2.9 min; no failure. Scored end to end with `../scripts/e10/score_untyped_run.py`.

## Full build, stopped: the estimate

Timeline. Started Dec 16 17:03; the laptop went to sleep at 17:07 and LangChain puts no timeout on its OpenAI
calls, so the process hung for a day on a lost connection after document 6 (fixed in the builder: per-call timeouts,
run under `caffeinate`). Resumed Dec 17 16:58; the project's spend limit was hit at 17:11 (8 documents failed on
429s; they are not written to the checkpoint, so nothing was lost); limit raised, resumed 17:44; stopped by us at
about 18:00 after document 12 (player/12 alone: 45 sections, 30 min, ~200 calls).

What 12 articles (60 sections of ~800 tokens; the corpus has 2,539) took, from `itext2kg_partial/usage.jsonl`:
384 LLM calls, 657k input (30k cached) and 214k output tokens (54k reasoning), 1,191 embedding calls (29k tokens),
40 min of wall time, i.e. about 6.4 LLM calls and 40 s per section. Linear projection to the corpus
(`partial_summary.json`, a lower bound because the matching pass runs over the whole graph for every section and the
graph grows): **about 16,250 LLM calls, 27.8M input and 9.1M output tokens, over 28 hours sequentially**. The paper's
Wukong build of the same corpus: 4,447 calls, 6.4M input, 1.1M output tokens, 18 minutes (report, `tab:cost`), so
roughly 3.7x the calls, 4.3x the input and 8x the output tokens.

What the 12-article graph looks like (`itext2kg_partial/graph/`): 619 entities under 49 labels (Person 196,
Organization 138, Event 41, Location 34, Publication 21, Article 20, Team 19, ...) and 1,577 relations under 358
predicate names, 172 of them used once; the player-team fact alone appears as `played_for` (111), `plays_for` (37)
and `signed_with` (25) between Person and Organization/Team. Many entities and relations are the articles' own
metadata (authors, publications, `reported_for`, `authored`, `published_by`), which the gold does not cover. Not
scored against the gold: 12 articles are too few for a Table 3 row, and a subset comparison was not pursued.

## Files

- `KARMA_inspection.md`: the inspection with file and line references.
- `itext2kg_pilot/`: meta, usage, mapping and the exported graph of the pilot.
- `itext2kg_partial/`: the stopped full build: `partial_summary.json` (usage, projection, graph statistics),
  `graph/` (the 12-article graph in the common format), `docs/` (per-document provenance), `usage.jsonl` (one line
  per call; 109 error lines are the 429s of the spend limit; the project id in them is redacted).
- `../scripts/e10/itext2kg_build.py`: the builder (with the per-call timeouts added on Dec 17);
  `../scripts/e10/itext2kg_partial_summary.py`: the summary and export of a stopped build;
  `../scripts/e10/score_untyped_run.py`: the scorer a finished build would use (Table 3 schema-free columns,
  coverage, three-level recall).
