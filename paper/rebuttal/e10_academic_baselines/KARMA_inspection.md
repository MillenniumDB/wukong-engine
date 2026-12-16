# KARMA (NeurIPS 2025): why it cannot be run on the NBA corpus as released

Inspected on 2026-12-16: GitHub YuxingLu613/KARMA at HEAD 23610bc (code from the 4c41e59 refactor of 2025-09-23),
read only, nothing changed. Line numbers refer to that commit. Paths are relative to the repository.

**Input and runs.** `main.py` processes one file per run (PDF or plain text; `pipeline.py:262-287`); folders are not
supported, and each run builds a fresh graph. `KARMAPipeline.process_batch` (`pipeline.py:371-402`) loops over files
sequentially into one in-memory graph, so a corpus needs a small driver.

**Every prompt is written for biomedical literature, with fixed type lists and no way to change them.**
- Reader (`karma/agents/reader/agent.py:229-246`): "You are a biomedical text relevance scorer. Rate how relevant each of
  the following segments is (0.0 to 1.0) for extracting new biomedical knowledge (e.g., relationships between diseases,
  drugs, genes, proteins)." Segments scoring below the threshold are dropped; the scorer sees the first 500 characters
  of each segment.
- Summarizer (`karma/agents/summarizer/agent.py:125-141`): "Summarize the following biomedical text in 2-4 sentences,
  keeping it under 100 words. ... Retain ALL technical terms (genes, proteins, drugs, diseases, chemicals) ... If the
  text contains very little scientific information ... return [LOW CONTENT]". The summary is cut to 100 words
  (`:155-169`) and is what the extractors see.
- Entity extraction (`karma/agents/entity_extraction/agent.py:38-107, 143-157`): seven fixed categories, DRUG, DISEASE,
  GENE, PROTEIN, CHEMICAL, PATHWAY, ANATOMY, with MeSH/NCBI identifiers; "Extract biomedical entities from the text
  below. Include diseases, drugs, genes, proteins, chemicals, pathways, cells, tissues".
- Relation extraction (`karma/agents/relationship_extraction/agent.py:37-126, 174-185`): TREATS, INHIBITS, ACTIVATES,
  CAUSES, ASSOCIATED_WITH, REGULATES, INCREASES/DECREASES, INTERACTS_WITH.
- No parameter takes entity or relation types; `--domain` is accepted (`pipeline.py:119`) and never used.

**Text handling.** Ingestion normalizes the text with `re.sub(r'\s+', ' ', text)` (`karma/agents/ingestion/agent.py:252`),
which removes every newline, so the reader's paragraph split (`reader/agent.py:121`) yields one segment per document,
and the summarizer then reduces the whole article to at most 100 words before any entity or relation is extracted.

**Which stages call the model.** Ingestion (metadata), reader (relevance), summarizer, entity extraction and relation
extraction: about five calls per document as shipped. Schema alignment, conflict resolution and the evaluator make no
LLM call: alignment types `Unknown` entities by rules (`schema_alignment/agent.py:62-89`), conflict resolution only
compares opposing biomedical relations (treats/causes, inhibits/activates, increases/decreases;
`conflict_resolution/agent.py:63-94`), the evaluator is a weighted sum of a confidence and two keyword heuristics
(`evaluator/agent.py:75-100`; `relationship_extraction/agent.py:205-206, 239-300`).

**The paper's model cannot be used without a code change.** The single call site (`karma/core/base_agent.py:60-120`)
always sends a hard-coded temperature (0.1 or 0.2 at the call sites: ingestion `:136`, reader `:249`, summarizer
`:144`, entity `:160`, relation `:188`), which gpt-5.6-luna rejects; each agent catches the error and falls back
silently (regex metadata, default relevance, keyword sentence picker, biomedical regexes that label any all-caps
token such as "NBA" as a Gene, `entity_extraction/agent.py:179-233`; relations `[]`), and the run reports success.

**Output.** `knowledge_graph_<ts>.json` holds entity names and triples (head, relation, tail, confidence) only: no entity
types, attributes, evidence or source documents; triples are appended across documents without entity resolution
(`pipeline.py:227-232`).

**Conclusion.** Running KARMA on NBA would require rewriting its five prompts and its segmentation and summary cap, and
adding provenance; the result would be a different system. The earlier single-file version (commit 82d68ba) is
closer to the paper (LLM scoring of triples, LLM typing, LLM debate) but reads a non-PDF `--input` as literal text and
would need the same prompt rewrite. We therefore report KARMA as not runnable on this corpus, with these reasons.
