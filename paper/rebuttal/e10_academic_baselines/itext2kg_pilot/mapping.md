Build an iText2KG knowledge graph over the UDA-Bench NBA corpus, incrementally, one document at a time.

    envs/itext2kg/bin/python baselines/itext2kg_build.py --data share/uda-nba-share/data/docs --out runs/itext2kg-full

Decisions (see mapping.md in the output):
- Version: itext2kg 1.1.0 (GitHub AuvaLab/itext2kg, 840aba2), class iText2KG. Same entity/relation extraction,
  matching and isolated-entity algorithm as the 2024 releases; async and structured output, which is what lets a
  reasoning model be used (0.0.7 pins langchain-openai 0.2.0, which cannot pass reasoning_effort).
- Schema: none. iText2KG takes none; its optional "document distiller" blueprint is a summary schema, not used
  (the README calls it recommended, not required).
- Sections: iText2KG has no chunker and processes one section per LLM context. Each article is split at paragraph
  boundaries into sections of about 800 tokens (the paper's chunk target), no overlap (the incremental matching
  links sections; overlap would duplicate relations).
- Incremental: build_graph(sections_of_document, existing_knowledge_graph=kg) per document, in corpus order,
  checkpoint after each document; sequential, as the tool is.
- Thresholds: ent_threshold 0.7, rel_threshold 0.7 (build_graph defaults; the values of the authors' article notebook).
- Model: gpt-5.6-luna, reasoning effort low, temperature 1 (the only value the model accepts). Structured output
  through response_format json_schema instead of the tool's default function calling, which the API refuses for this
  model with a reasoning effort on chat completions; schemas and prompts unchanged. Embeddings:
  text-embedding-3-small, the embedder of the paper's other baselines.
- Provenance: iText2KG keeps none. For each document we record the entities that are new after it and the endpoints
  of the relations it added (docs/<key>.json), which gives the entity-to-article links the support checks need.

Outputs in --out: graph/nodes.jsonl, graph/edges.jsonl (untyped: name and LLM label per entity; predicate per
edge), graph.pkl (the KnowledgeGraph), docs/*.json, usage.jsonl, meta.json, mapping.md.
