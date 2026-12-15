# E11: factual answers for the rebuttal

Verified against the engine on branch `paper-experiments`, commit `2a94012`, on 15 December 2026. Paths are
relative to the engine repository. Written to be pasted into the rebuttal after the authors edit them.

## Data model and policies (jEXV Q1, Q2, NP2; dqEG Q5; a5f6 Q3)

- **Graph model.** A typed property graph. An entity type declares a description, fields and one primary-key
  field. A relation type declares a description, ordered endpoint pairs (source type, target type, each with the
  context level it is extracted at), optional fields and an optional primary-key field. Every field value is a
  string: `string` is the only data type in this release (`src/wukong_engine/core/knowledge/model/values/data_type.py`;
  integer, float and boolean are reserved but not enabled). Numeric constraints are therefore expressed as
  regular expressions on the string (format, digits only, units), and range checks are not supported yet.
- **Primary key of a relation.** Used only by the `primary_key` identity policy of relations: two observations are
  the same relation when they join the same endpoints and agree on the key field after normalization. Example:
  `PlaysFor` keyed by `tenure`, so a player keeps one `latest` and one `former` edge per team.
- **Identity (deduplication) policies.** Entities: `primary_key`, the only one implemented
  (`src/wukong_engine/core/knowledge/model/values/identity_policy.py`); `identity` and `string` in the JSON Schema
  are accepted aliases of it (`infrastructure/definitions/knowledge/schemas/entity_type.py:39`) and will be removed
  from the schema. Relations: `none` (every observation is an edge), `endpoints` (one edge per ordered pair of
  endpoints), `primary_key` (endpoints plus key). The `custom` slot names a policy registered in code; none is
  registered in this release, so the MinHash example in Section 2 describes an extension point, not a shipped
  policy, and the sentence will be corrected.
- **Merge strategies.** `keep` (first value wins), `replace` (last wins), `longest`, `shortest`
  (`core/knowledge/model/values/merge_strategy.py`); set per type or per field; default `keep`. In the NBA schema
  no strategy is declared, so every type merges with `keep`. Processing order is document level first, then
  chunks in document order.
- **Retrieval modes of a field.** `extract` (the LLM fills it), `default` (the pipeline fills the declared
  default value; the field is not asked of the model), `skip` (the field is not requested in that context) and
  `load` (the value is read from document metadata, for document-level keys such as a title)
  (`core/extraction/model/values/retrieval_mode.py`). Relation fields support `extract` and `default`.
- **Contexts.** An extraction context is a collection plus a level, `document` or `chunk`. At document level the
  document is the entity: one entity per type per document, extracted from the first 8,000 tokens; a second one
  is rejected (`EXTRA_DOCUMENT_ENTITY`). At chunk level entities are mentions inside a passage. Instructions attached
  to a context are free text and are inserted verbatim into the prompt under the type's definition for that level.

## Constraints and validation (jEXV Q3; a5f6 W4)

Checked by the pipeline on every returned object, after the LLM call, in
`app/data_extraction/elements/values/rejection.py` terms: unknown or unrequested type; missing required field or
key (`MISSING_VALUE`); value outside the closed set (`INVALID_OPTION`) or not matching the regex (`REGEX_MISMATCH`);
key that normalizes to nothing (`INVALID_PRIMARY_KEY`); relation endpoint missing, not among the candidates shown to
the model, or of a type/context pair the relation does not declare (`MISSING_ENDPOINT`, `UNRESOLVED_ENDPOINT`,
`INVALID_ENDPOINT`); self-loop on an irreflexive relation; second document-level entity of a type. A failed
constraint on a required field or key discards the object; on an optional field it unsets only the value. The
same constraints are also shown to the model in the prompt and enforced as a strict JSON response schema
(OpenAI structured output, `strict: true`, `infrastructure/llm/openai/client.py:103`), so most violations never
reach validation. Every rejection is counted per job and reason, and the raw model response is stored per job.

## STRICT graph type (jEXV Q4)

`STRICT` is PG-Schema's keyword for a closed graph type: every node and edge of a conforming graph must be an
instance of one of the declared node or edge types, with exactly the declared labels and properties. Its
alternative, `LOOSE`, admits additional content. Wukong graphs are STRICT by construction because the pipeline
materializes only objects that passed validation against a declared type.

## Segmentation and what a request contains (jEXV Q5, Q6, NP3)

- Contexts do not change segmentation. Each document is segmented once, recursively along headings,
  paragraphs, lines, sentences and words, with an 800-token target and 120-token overlap (Appendix A.1). A
  document-level context sends the document prefix; a chunk-level context sends each chunk.
- One request per source text, for all entity types pending at that level
  (`app/data_extraction/services/request_builder.py`, `EntityExtractionRequestBuilder`). It is assembled as:
  collection metadata (domain, language); the task statement for the level; the definitions of the requested
  entity types, each with its description and, per field, description, instructions, examples, allowed values,
  regular expression and required flag; the delimited source text; and a JSON response schema generated from
  the same types. There is no separate named-entity recognizer: the model returns the entities as JSON.
- One relation request per chunk (`RelationshipExtractionRequestBuilder`): the definitions of the relation
  types feasible for that chunk, with endpoint types and fields; the candidate entities with request-local
  identifiers, their keys and known values; the chunk text; and the response schema. Candidates are exactly the
  entities observed in that chunk plus the document-level entities of its parent document
  (`request_builder.py:471`). A relation whose endpoints never co-occur in one chunk, and neither of which is
  the document's entity, is therefore not extractable: the evidence must be local. On NBA every article's
  subject is a document-level entity and so a candidate in all of its chunks.
- Which parts of the definitions matter is what Table 6 measures (bindings, guidance, validation, policies).

## Identity computation (jEXV NP3; P7tZ Q1, Q2)

Keys are normalized in `infrastructure/normalization/primary_key/default_normalizer.py`: Unicode NFKC, case
folding, transliteration to ASCII, removal of characters outside the allowed set, dash and whitespace
normalization, trimming; a key that keeps no letter or digit is rejected. Identity is derived from the entity
type, the normalized key and the normalization version (`v1`), so the same key from any chunk, document or run
maps to the same node. Consequences: the key must be produced in every chunk where an entity is observed, which
is why instructions such as "write the full team name, never the nickname alone" are part of the schema; a
mention whose key normalizes differently stays a separate node (8 split entities of 216 per build with the
paper's model, 22 with gpt-4.1-mini). Keys are single fields: there are no compound keys, and the key must use
mode `extract` or `load` (`core/knowledge/model/entity_type.py:95-110`), so a defaulted key is not allowed. A
document-level type can take its key from metadata with `load`.

## Provenance (jEXV Q7, NP4)

Documents and chunks are stored objects: a chunk keeps its text and its exact span in the document, a document
its source URI. `entity_provenance` links every entity to each document or chunk where it was observed, with the
level; `relationship_provenance` links every relation to each chunk it was extracted from; each job keeps its raw
model response and its rejections. The Neo4j export materializes this as `Document` and `Chunk` nodes with
`ChunkOf` and `ExtractedFrom` edges, which is how the QA agent and the support checks of Table 3 trace a value to
its article.

## Ontology reuse and semantics (jEXV Q8, NP4; a5f6 W4 on the title)

XSchema types are local names. An existing ontology is reused by compiling it into an XSchema, as done
mechanically for the ten Text2KGBench ontologies (classes to entity types, relations to relation types with
domain and range as endpoints). The language has no class or property hierarchies, axioms, IRIs or grounding to
external vocabularies, so it guarantees structural conformance to a property-graph schema, not semantic
interoperability with an ontology. We will say "schema" wherever the paper means that, and keep "ontology" for
the Text2KGBench ontologies.

## Example 2.1, Example 2.2 and Appendix F (a5f6 W5)

- Example 2.1 is written in the abstract syntax of Section 2.1, with named extraction contexts; the engine's
  concrete syntax, which Appendix F excerpts, binds collection and level directly on each entity type
  (`document_collections` with `context_level`) and on each endpoint (`source_context_levels`,
  `target_context_levels`). The example will be rewritten in the concrete syntax so that it validates.
- `NewsArticle` is keyed by `title`; the PG-Key `FOR (x:newsArticleType) EXCLUSIVE MANDATORY SINGLETON x.title`
  was omitted from Example 2.2 and will be added.
- A primary key does not override `required`: the engine refuses a schema whose key field is not declared
  `required: true` (`entity_type.py:101`). The JSON Schema will state the rule.
- PG-Key validity holds under the `primary_key` identity policy, the only one Wukong implements for entities. The
  transpilation emits the key constraint only for that policy; under `none` or a custom policy without key
  uniqueness no PG-Key is emitted. Section 2.2 will say so.

## Metrics (P7tZ Q4, Q5, Q6, W3)

- Q4: the corrected Text2KGBench gold removes triples whose relation label is not in the ontology. The 15% figure
  is a different check: among triples whose relation is in the ontology, the share whose subject or object is
  not an instance of the relation's declared domain or range, as judged by one typing pass applied to every
  system and to the gold. The Types column is computed over all test sentences on those triples, so removed
  triples do not enter it.
- Q5: no. Table 3 aligns gold relations and graph edges one-to-one (CEAF) between matched entities, so a
  duplicated edge costs precision and a split entity can cost recall; Table 4 is the benchmark's own evaluator on
  sentence-level triples with exact string matching.
- Q6: the benchmark defines a player's team as the current one and a team's city as the latest one, so these
  119 facts have exactly one correct value and standard precision and recall apply; the other relations are
  many-to-many and are scored by alignment.
- W3: Section 4.5 uses the NBA collection (216 articles, 955 gold values). From s3 to s4 only the relation
  identity policies change, so only the edge count moves; the differences of one or two values in the other
  columns are inside the spread of the three builds.
