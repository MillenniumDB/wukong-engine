# E10 — KARMA and iText2KG (a5f6 W3/Q4)

Status (2026-12-16): KARMA inspected, not runnable as released (`KARMA_inspection.md`). iText2KG runs: pilot on
three articles done (`itext2kg_pilot/`), full build over the 216 articles in progress.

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

## Files

- `KARMA_inspection.md`: the inspection with file and line references.
- `itext2kg_pilot/`: meta, usage, mapping and the exported graph of the pilot.
- `itext2kg_full/`: [pending] the full build's meta, usage, exported graph, Table 3 row, coverage and strict recall.
