# Rebuttal draft, submission 4301 (for the authors to edit)

Written for the four reviewers. Markers: **[PENDING: ...]** = a number we do not have yet; **[DECISION]** = the
authors must choose. Every number below is in `paper/rebuttal/` (see its README) or in the submitted paper. The
OpenReview length limit is not known yet: the "General response" and the numbered answers are the core; the
prose under each weakness can be shortened first.

---

## General response

We thank the reviewers for careful and constructive reviews. During the rebuttal period we (i) rebuilt the NBA
graph with a smaller extraction model, (ii) recounted several quantities on the graphs and QA traces of the
submission without new LLM calls, and (iii) checked every implementation question against the code. We summarize
the new evidence here and answer each reviewer below.

**1. A smaller extraction model (dqEG W2/Q1, a5f6 W3/Q2).** We rebuilt the NBA graph three times with
`gpt-4.1-mini`, with the submitted schema and configuration and the model as the only change. Table 3 columns,
small model vs. the paper's model (ranges over three builds): entities F1 94 vs. 98, relations 88–89 vs. 91–93,
attribute values 94 vs. 94 (exact recall 92–93 vs. 91), single-valued relations 62–66 vs. 83–84, edge and value
conformance 100/100 vs. 100/100, unsupported names/values 0.0%/1.1–1.2% vs. 0.1–0.3%/0.2–0.4%, split entities
21–23 vs. 7–9. Strict validation does more work with the weaker model: 5.8–6.5% of the proposed relations are
rejected (0.5% with the paper's model), almost all `PlaysFor` edges whose endpoint has the wrong type, and that is
what keeps conformance at 100%. Downstream QA with the unchanged protocol (same questions, same Cypher agent):
macro F1 0.51 (0.49–0.52) vs. 0.44 (0.43–0.46); paired over the 101 questions, +0.06 [+0.02, +0.11] in favour of
the small model's graphs, which remain far above every other system (closest: OntoGPT, +0.17 [+0.11, +0.22]).
The build is also cheaper and faster: 0.43M output tokens vs. 1.1M, 9–11 min vs. 18. So a smaller model costs
precision in relations and deduplication, which the validation layer partly absorbs, and costs nothing in
query-answering. **[PENDING: the same with an open-weight model, gpt-oss-120b, served locally.]**

**2. Query-usable recall of the schema-free graphs (dqEG W3/Q3).** Over the same 955 gold attribute values, we
report three levels: the value is anywhere in the text attached to the matched entity (the paper's count), the
value appears in the form the schema prescribes (what a string query could retrieve), and the value sits in a typed
field. LightRAG: 714 (75%) / 469 (49%) / 0; GraphRAG: 729 (76%) / 477 (50%) / 0; Wukong: 871 / 871 / 871 (91%).
The form is lost mainly on birth dates (0 of 141 for both), populations (0 of 29) and positions; nationalities,
colleges, draft years and purchase years survive. We will add the three-level table to Section 4.3.

**3. One-attempt QA (a5f6 W3/Q4).** Recounted from the stored traces, scoring a question 0 whenever the first
Cypher query failed or returned no rows: Wukong 0.31 (vs. 0.44 with up to four attempts), OntoGPT 0.25 (0.34),
Neo4j GraphRAG 0.08 (0.13), LlamaIndex 0.05 (0.10); the first query returned rows for 66% / 50% / 44% / 43% of
the questions. The ranking does not change; Wukong's one-attempt score stays above the LLM alone (0.25) and
LightRAG's best mode (0.18), and the paired gap to OntoGPT is +0.06 [+0.00, +0.11]. The agent only ever sees the
database error or "no rows", never the gold.

**4. Why the ontology-only Wukong scores 0.27 on Text2KGBench (a5f6 W1/Q2).** Over the three ontology-only
builds, 4,482 gold triples have both arguments in their sentence; 41.5–42.4% are recovered. The losses: one
argument not extracted as an entity, 36%; both extracted but with types the relation does not admit, 31%
(e.g. `platform` admits only `Computer`, while the texts' subjects were extracted as `ComputerModel`); both
found but no relation emitted, 16%; neither extracted, 10%; right pair, different relation, 8%. Literal objects
(dates, quantities) that the benchmark forces to be nodes are 24% of the gold and have recall 0.11, against 0.32
for typed-entity objects. A zero-shot prompt pays neither the type-admissibility cost nor the literal-as-node
cost, which is the gap to 0.32–0.34; the full schema recovers it (0.38) precisely through the literal properties
and the entity examples, while keeping type conformance at 0.94 (prompting 0.87, EDC+R 0.74, gold itself 0.85).

**5. How often strict validation blocks Stage 2 (a5f6 W4/Q4).** In every schema we ran, the only required
entity field is the primary key. Entities rejected for a missing required value: 5 of 14,198 returned
observations (Text2KGBench, ontology only), 0–11 of ~12,500 per build (full schema), 1 of 13,919 (NBA, paper's
model, one build) and 7–14 of ~14,200 (NBA, small model, three builds). Relations rejected because an endpoint
was not among the chunk's candidates: 3–6 of 7,270–7,453 (small model) **[PENDING: paper's three builds]**. The
upper bound on relations lost to required-field rejection is therefore well under 1%.

**6. Pending at submission of this response.** **[PENDING: Neo4j GraphRAG and LlamaIndex with the schema's
instructions and examples placed in their property descriptions (a5f6 Q1); Wukong s0 and s3 downstream QA (a5f6
Q1/Q3); QA on held-out questions written by a person who did not see the gold tables (dqEG Q2).]**

**Text corrections we will make:** Example 2.1 rewritten in the concrete syntax of Appendix F; the missing PG-Key
of `NewsArticle` in Example 2.2; the sentence in Section 2 describing a MinHash custom policy (an extension point,
not a shipped policy); `identity`/`string` removed from the JSON Schema (aliases of `primary_key`); "ontology"
replaced by "schema" wherever the paper means a property-graph schema; Section 4.5 stating that it uses the NBA
collection; the three-level recall table; the small-model and one-attempt rows.

---

## Reviewer dqEG

**W1 (novelty is in the integration; "middle ground" framing).** We agree that attaching instructions to a schema
is not new and say so in Section 5. Our claim is narrower and, we think, still useful: one declarative artifact
that fixes *where* each type is read from (document or chunk contexts), *which* entities can be endpoints of a
relation and at which level, how observations are reconciled, and what graph type results, executed by an engine
whose two stages are derived from it. That the coupling matters beyond the schema's text is what the OntoGPT
comparison shows: same descriptions, instructions, examples and value sets, 0.10 lower QA with four attempts,
+0.06 [+0.00, +0.11] with one. We will tone down the abstract's framing to "a declarative artifact that couples
schema and extraction", and say that the contribution is the language, its engine and the evaluation.

**W2 (one model, one LLM-drafted schema).** See General response 1 for the smaller model. For the schema without
human correction (also P7tZ Q3): we diffed the LLM draft against the submitted schema field by field. Descriptions,
instructions, regular expressions, required fields, identity policies, contexts and domain text are identical.
The human revision changed two things: the examples of 9 fields, which we replaced because the draft had quoted
values from the gold tables (a run with them would be contaminated, which is why we do not report one), and one
added field, `Player.current_team`, whose effect is the current-team precision (46% with the team on the edge
only, 90% with the field). Under the coverage protocol of Appendix B the draft already finds 889 of 990 gold
cells and 139 of 185 relations against 893–901 and 139–142 for the submitted schema. **[PENDING: confirm with the
schema's author that `workspace/` is the untouched draft.]**

**W3 (generous comparison for schema-free graphs).** Agreed; see General response 2. Under the "form a query
could retrieve" criterion the schema-free graphs hold about half of the gold values, and none in a typed field.

**W4 and Q2 (questions the schema author did not anticipate).** The schema was written for the gold tables'
content by design, as the reviewer notes; the 132 benchmark questions were not consulted. To test questions the
author could not anticipate we are collecting a small set written by a person from the articles alone, without
the gold tables, the question list or the schema, with answers checked against the articles; we will run the
unchanged protocol on the existing graphs and report, per question, whether it is expressible in the submitted
schema. **[PENDING: results.]**

**Q1.** Both: smaller model done (General response 1); uncorrected schema answered by the diff above.

**Q3.** General response 2.

**Q4 (which features explain the advantage over OntoGPT).** OntoGPT already has the field-level guidance, so
guidance (s1→s2 in Table 6, exact attributes 467→861) is not the difference. What OntoGPT lacks is the context
binding and endpoint binding: it extracts one chunk at a time with no notion of the document's subject, so the
player of an article is re-extracted from every chunk and relations are proposed among chunk mentions only;
Wukong extracts the subject once at document level and offers it as a candidate endpoint in every chunk. This is
visible in the single-valued relations (current team F1 84 vs. 81) and in splits (8 vs. **[PENDING: OntoGPT
split count, Table 3]**), and in Wukong s0, which has contexts and endpoint binding but no guidance and no
validation and already finds 133 of 148 relations. Reconciliation policies (s3→s4) only remove duplicate edges
(5,149→3,212) and move nothing else; we will say so explicitly.

**Q5 (numeric fields).** Not in this release: every field value is a string, and the checks are regular
expressions and closed value sets, so a format or a unit can be enforced ("digits only", "YYYY/M/D") but not a
range or a unit conversion. Merge strategies are `keep`, `replace`, `longest`, `shortest`. Typed values and range
checks are the natural next step and we will list them in Limitations.

---

## Reviewer a5f6

**W1 (confounded NBA baselines; ontology-only Text2KGBench).** We are running Neo4j GraphRAG and LlamaIndex with
the schema's domain description, field instructions, examples, allowed values and formats appended to their
property descriptions and prompts, pipelines unchanged **[PENDING: results]**; the reviewer is right that this is
the fair control. What the guidance cannot give them is the document's subject (they record only the chunk of a
mention) and type-scoped identity, and those are what breaks their QA (0.13 and 0.10). Wukong s0 in Tables 3 and
5: **[PENDING: s0 export]**; what we have from Table 6: s0 finds 205 of 216 entities with 62 splits, 449 exact
values of 955 and 133 of 148 relations. The ontology-only error breakdown is General response 4.

**W2 (reconciliation under-validated; defaults in s0–s3).** Defaults (Q3): in s0–s3 entities are identified by
their primary key (the only entity policy the engine implements) and relations use `none`, i.e. every
observation is an edge; s4 adds only the relation policies (`PlaysFor` by endpoints plus `tenure`, `LocatedIn` and
`Owns` by endpoints). That is why s3→s4 moves the edge count (5,149→3,212) and nothing else: entity merging is
the same by construction. The merge strategy is the engine default `keep` everywhere. Cross-document aliases are
indeed not merged: identity is the normalized key, which the schema's instructions make stable ("full team name,
never the nickname"); the residue is the 8 split entities of 216. s3 vs. s4 on QA: **[PENDING: s3 export]**; we
expect a small effect, since the duplicate edges of s3 are visible to the agent but do not change set answers.

**W3 (KARMA, iText2KG; single LLM; narrow QA).** KARMA and iText2KG were not omitted for a recorded reason. On
inspection, neither accepts a target schema: iText2KG extracts entities and relations and merges them by
embedding similarity (cosine 0.7), and KARMA is a multi-agent pipeline with fixed types for biomedical literature.
They would enter as schema-free comparators next to KGGen, not as schema-guided ones. **[DECISION: run them on
NBA for the camera-ready, or state the above.]** Single LLM: General response 1 and the pending open-weight run.
QA setup: General response 3 for the one-attempt score; the one-article-per-entity structure is also what the
gold tables encode for every system, and the pending held-out questions (dqEG Q2) address the narrowness in part.

**W4 (locality; "Ontology").** The locality constraint is as the reviewer describes and we will state it: the
candidates for a chunk are the entities observed in that chunk plus the document-level entities of its document,
so a relation between two chunk-level entities that never co-occur is not extracted. On NBA every article's
subject is a document-level entity and therefore a candidate in all of its chunks. The required-field effect is
General response 5: the only required field is the key, and its rejections are a few per ten thousand
observations. "Ontology": agreed; XSchema is a typed property-graph schema with no hierarchies or axioms, and we
will use "schema" throughout and keep "ontology" for the Text2KGBench ontologies.

**W5 (specification inconsistencies).** All five are right and will be fixed: Example 2.1 is in the abstract
syntax of Section 2.1 and will be rewritten in the concrete syntax of Appendix F (`document_collections` with
`context_level`; `source_context_levels` on endpoints); `identity` and `string` are loader aliases of
`primary_key` and will be removed; `NewsArticle` gets its PG-Key; a key field must be declared `required: true`
(the engine refuses the schema otherwise) and the text will say so; PG-Key validity holds under the
`primary_key` policy, which is the only one implemented for entities, and the transpilation emits the key
constraint only then.

**Q1.** Pending runs (W1). **Q2.** General response 4; open-weight pending. **Q3.** W2 above. **Q4.** General
responses 3 and 5; W3 above.

---

## Reviewer P7tZ

**W1 (authoring effort; hard scenarios).** We will add a paragraph. The NBA schema is 4 entity types, 3 relation
types and 24 fields (15 with instructions, 10 with examples, 13 with a regular expression, 1 with a closed value
set), 17 kB of JSON, drafted by an LLM from the gold
tables' column descriptions and revised by hand in the two ways described under dqEG W2. Scenarios where an
extraction schema is hard to write, which we will list: domains without a small closed set of types; entities
with no stable textual key (events, product variants, people named only by role), since identity is key-based;
facts spread over documents none of which is "about" either endpoint, since relation evidence must be local to a
chunk or involve the document's subject; values that need typed comparison or units; and corpora where the
schema must evolve while the graph is being built.

**Q1 (where must the key appear).** At document level the key is extracted once, from the document's first
8,000 tokens, and the entity is then a candidate endpoint in every chunk of that document without being mentioned
again. At chunk level each mention must carry the key, because the identity of a chunk observation is its
normalized key; a mention whose key normalizes differently becomes a separate node. So: only in the document
that describes the entity for document-level types, in every chunk of mention for chunk-level types.

**Q2 (compound or default keys).** Neither. A key is a single field with mode `extract` or `load` (`load`
reads it from document metadata, e.g. a title); a `default` mode exists for non-key fields.

**Q3 (LLM draft vs. revised schema).** The diff under dqEG W2: no definition changed; nine fields' examples
replaced (they quoted gold values) and one field added.

**W2, Q5 (metrics of Tables 3 and 4).** They measure different things and we will say why. Table 3 scores a graph
against gold *tables*: entities are aligned one-to-one with gold rows (CEAF), attribute values are scored per
cell, and relations are aligned between matched entities, so a duplicated edge costs precision and a split
entity costs recall. Table 4 is Text2KGBench's own evaluator on sentence-level triples with exact string matching,
which lets us compare with the published systems. Relation P/R/F1 in Table 3 are therefore not the triple
P/R/F1 of Table 4.

**Q4 (Types column).** The corrected gold removes triples whose relation label is not in the ontology. The 15%
is a different check, applied to the remaining triples: the share whose subject or object is not an instance of
the relation's domain or range, judged by one typing pass applied to every system and to the gold itself. The
Types column is computed over all test sentences on those triples, so removed triples do not enter it.

**Q6 (single-valued relations).** The benchmark defines a player's team as the current one and a team's city as
the latest one, so these 119 facts have exactly one correct value and ordinary precision and recall apply; the
other relations are many-to-many and are scored by alignment.

**W3 (Section 4.5 dataset; contradiction).** Section 4.5 uses the NBA collection (216 articles, 955 gold values);
we will state it. From s3 to s4 only the relation identity policies change, so only the edge count moves; the
differences of one or two values in the other columns are within the spread of the three builds, and the text will
say so instead of reading them as effects.

---

## Reviewer jEXV

**NP1 (formal definition).** We will add a compact definition to Section 2.1. An extraction schema is a tuple
(C, E, R, π): C a set of document collections; E a set of entity types, each with a name, a set of fields (every
field a string with a required flag, a retrieval mode in {extract, default, skip, load}, optional constraints:
regular expression, closed value set, default; and optional instructions and examples), one key field, an identity
policy (primary key), a merge strategy in {keep, replace, longest, shortest}, and a set of extraction contexts,
each a pair (collection, level ∈ {document, chunk}) with optional free-text instructions; R a set of relation
types, each with a name, a set of admissible endpoint pairs ((e₁, l₁), (e₂, l₂)) over E × levels, optional
fields, an optional key and an identity policy in {none, endpoints, primary key}; and π the projection that maps E
to PG-Schema node types with their properties and a PG-Key on the key field, and R to edge types restricted to the
declared endpoint types, yielding a STRICT graph type. The graphs it describes are closed typed property graphs;
the language has no type hierarchies, axioms or external vocabularies. An instance is valid when every node and
edge is an instance of a declared type and satisfies the field constraints.

**NP2 (custom policies).** This release implements exactly the policies above; `custom` in Appendix F names a
policy registered in code, of which there is none, so the MinHash sentence of Section 2 will be corrected to
describe an extension point.

**NP3 (what Algorithm 1 does).** Stage 1 issues one request per source text (a document prefix or a chunk) for
all entity types bound to that level, containing the collection's domain and language, the type definitions with
their field descriptions, instructions, examples, allowed values and regular expressions, the text, and a strict
JSON response schema generated from the same types; the response is validated (unknown type, missing required
value, value outside the set, regex mismatch, empty key, second document-level entity) and accepted entities are
merged by (type, normalized key). Stage 2 issues one request per chunk for the relation types whose endpoint
types have candidates, listing the candidates (the chunk's entities plus its document's entities) with local
identifiers, and validates endpoints, fields and keys the same way. There is no separate named-entity recognizer.

**NP4 (structural vs. semantic interoperability; provenance).** XSchema guarantees structural conformance to a
property-graph schema, not semantic interoperability: types are local names; an existing ontology is reused by
compiling it into an XSchema (as we did mechanically for the ten Text2KGBench ontologies), and nothing grounds a
type to an IRI. Provenance is kept per observation: every entity is linked to each document or chunk where it
was observed, every relation to each chunk it came from, each chunk keeps its exact span, and each request keeps
its raw response and its rejections; the export materializes documents and chunks as nodes, which is how the QA
agent and the support checks of Table 3 trace a value to its article. We will say both things in Section 2.

**Q1–Q8.** Q1: typed property graph; a relation's key is the field that, with the endpoints, identifies an edge
under the primary-key policy (e.g. `PlaysFor` by `tenure`); policies and strategies as in NP1; a context is a
(collection, level) pair; instructions are free text inserted under the type's definition for that level;
"extraction level" in the figure is the level of the context. Q2: the retrieval modes are the four in NP1;
there are no other extraction strategies. Q3: the constraints in NP3, checked both in the response schema and
after the call. Q4: STRICT is PG-Schema's closed graph type: every node and edge must be an instance of a declared
type with exactly its labels and properties. Q5: contexts do not change segmentation; documents are segmented
once (800-token target, 120 overlap), a document context sends the prefix, a chunk context sends each chunk.
Q6: NP3. Q7, Q8: NP4.
