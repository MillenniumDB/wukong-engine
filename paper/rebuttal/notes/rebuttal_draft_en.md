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

**1. Guidance-matched schema-guided baselines (a5f6 W1/Q1).** We re-ran Neo4j GraphRAG and LlamaIndex with
the XSchema's text rendered mechanically into their property descriptions and extraction prompts: domain and type
descriptions, field instructions, examples, allowed values and formats, which fields belong to which type, and the
article type of each chunk; pipelines, chunking, model, resolution and export unchanged; three builds each;
effective prompts frozen before the runs. Table 3 (F1, mean of three builds): Neo4j GraphRAG goes from entities
88 / relations 88 / attributes 91 / single-valued relations 69 / value conformance 66 / split entities 51 to
97 / 95 / 93 / 73 / 100 / 9: it matches Wukong on entities (98) and exceeds it on relations (92), with attributes
93 vs. 94 and single-valued relations 73 vs. 84. LlamaIndex improves on entities, relations and conformance
(99 / 97 / 100) but its attribute F1 falls from 51 to 46, because its store overwrites a node's properties on every
later mention of the same name (native behaviour, unchanged). QA with the unchanged agent: Neo4j GraphRAG 0.13 →
0.32 (0.31–0.34), LlamaIndex 0.10 → 0.21 (0.20–0.22); Wukong 0.44. Paired per question: Wukong − Neo4j+guidance
+0.12 [+0.08, +0.16]; Wukong − LlamaIndex+guidance +0.23 [+0.18, +0.28]; Neo4j+guidance − OntoGPT −0.02
[−0.09, +0.05]. The reviewer is right that part of the gap was the text: matched text closes most of the
graph-quality gap and about 60% of the QA gap. The remainder, +0.12, is what executing the schema adds (the
document's subject as an entity and a candidate endpoint in every chunk, endpoint candidates, validation,
reconciliation), at a lower cost (Neo4j+guidance 8.6M input / 0.57M output tokens per build vs. Wukong
6.4M / 0.40M). Even the small-model Wukong graphs of item 2 stay above the guidance-matched Neo4j GraphRAG
(+0.18 [+0.14, +0.23]).

**2. A smaller extraction model (dqEG W2/Q1, a5f6 W3/Q2).** We rebuilt the NBA graph three times with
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
query answering. **[PENDING: the same with an open-weight model, gpt-oss-120b, served locally.]**

**3. Which schema components matter for QA, and whether reconciliation matters beyond graph size (dqEG Q4,
a5f6 W2/Q3).** We ran the unchanged QA protocol on the ablation graphs of Table 6 (three builds
each): s0 core 0.10, s1 +bindings 0.17, s2 +guidance 0.39, s3 +validation 0.36, s4 full 0.44. Paired steps:
bindings +0.08 [+0.05, +0.11] (Select +0.26); guidance +0.21 [+0.16, +0.26] (Agg +0.51, Mixed +0.25, Filter
+0.19); validation −0.03 [−0.05, −0.01]; reconciliation policies +0.09 [+0.05, +0.12], almost all on Join (+0.21
[+0.13, +0.29], 12 wins, 0 ties, 1 loss). Validation keeps conformance (value conformance 99.8 → 100) but does
not help the agent, and we will say so. On s3 vs. s4 (a5f6 Q3): the defaults in s0–s3 are primary-key identity
for entities and `none` for relations (every observation is an edge); s4 adds only the relation policies. Replaying
the *same* Cypher queries on the other graph of the same build index separates the graph from query writing:
s4's queries score 0.476 on s4 and 0.398 on s3 (+0.078 [+0.053, +0.105]); s3's queries score 0.374 on s3 and
0.458 on s4. The mechanism is duplicate rows: on s3 the same Join queries return a median of 828 rows against 98,
with 341,207 exact duplicate rows over the replayed Join answers against 0. Applying s4's policies to the s3
graphs leaves the same distinct endpoint pairs (3,336 edges vs. 3,284): the 5,149 → 3,212 drop is repeated
observations of the same facts (up to 42 copies of one edge), not lost facts; the split entities (8 → 8) are the
same name variants under the same entity identity; the wrong-value counts (19 → 21) are variation between
independent builds (12 cells are wrong in every build of both).

**4. Query-usable recall of the schema-free graphs (dqEG W3/Q3).** Over the same 955 gold attribute values, we
report three levels: the value is anywhere in the text attached to the matched entity (the paper's count), the
value appears in the form the schema prescribes (what a string query could retrieve), and the value sits in a typed
field. LightRAG: 714 (75%) / 469 (49%) / 0; GraphRAG: 729 (76%) / 477 (50%) / 0; KGGen: 488 (51%) / 342 (36%) / 0; Wukong: 871 / 871 / 871 (91%).
The form is lost mainly on birth dates (0 of 141 for both), populations (0 of 29) and positions; nationalities,
colleges, draft years and purchase years survive. We will add the three-level table to Section 4.3.

**5. One-attempt QA (a5f6 W3/Q4).** Recounted from the stored traces, scoring a question 0 whenever the first
Cypher query failed or returned no rows: Wukong 0.31 (vs. 0.44 with up to four attempts), OntoGPT 0.25 (0.34),
Neo4j GraphRAG 0.08 (0.13), LlamaIndex 0.05 (0.10); the first query returned rows for 66% / 50% / 44% / 43% of
the questions. The ranking does not change; Wukong's one-attempt score stays above the LLM alone (0.25) and
LightRAG's best mode (0.18), and the paired gap to OntoGPT is +0.06 [+0.00, +0.11]. The agent only ever sees the
database error or "no rows", never the gold.

**6. Why the ontology-only Wukong scores 0.27 on Text2KGBench (a5f6 W1/Q2).** Over the three ontology-only
builds, 4,482 gold triples have both arguments in their sentence; 41.5–42.4% are recovered. The losses: one
argument not extracted as an entity, 36%; both extracted but with types the relation does not admit, 31%
(e.g. `platform` admits only `Computer`, while the texts' subjects were extracted as `ComputerModel`); both
found but no relation emitted, 16%; neither extracted, 10%; right pair, different relation, 8%. Literal objects
(dates, quantities) that the benchmark forces to be nodes are 24% of the gold and have recall 0.11, against 0.32
for typed-entity objects. A zero-shot prompt pays neither the type-admissibility cost nor the literal-as-node
cost, which is the gap to 0.32–0.34; the full schema recovers it (0.38) precisely through the literal properties
and the entity examples, while keeping type conformance at 0.94 (prompting 0.87, EDC+R 0.74, gold itself 0.85).

**7. How often strict validation blocks Stage 2 (a5f6 W4/Q4).** In every schema we ran, the only required
entity field is the primary key. Entities rejected for a missing required value: 5 of 14,198 returned
observations (Text2KGBench, ontology only), 0–11 of ~12,500 per build (full schema), 2–5 of ~13,900 (NBA, paper's
model, three builds) and 7–14 of ~14,200 (NBA, small model, three builds). Relations rejected because an endpoint
was not among the chunk's candidates: 3–6 of 7,270–7,453 (small model) and 3–8 of ~5,200 (paper's three builds, every rejection traced through
the stored raw response to the final graph). Relations rejected for a missing key, i.e. `PlaysFor` without a
tenure: 40, 26 and 31 per paper build (0.5–0.8%), all roster mentions in team-article chunks, none a gold fact,
and 17, 7 and 12 of them present in the graph from another observation. The upper bound on relations lost to
required-field rejection is therefore well under 1%.

**8. Pending at submission of this response.** **[PENDING: open-weight model (item 2); the full iText2KG run (a5f6 W3).]**

**Text corrections we will make:** Example 2.1 rewritten in the concrete syntax of Appendix F; the missing PG-Key
of `NewsArticle` in Example 2.2; the sentence in Section 2 describing a MinHash custom policy (an extension point,
not a shipped policy); `identity`/`string` removed from the JSON Schema (aliases of `primary_key`); "ontology"
replaced by "schema" wherever the paper means a property-graph schema; Section 4.5 stating that it uses the NBA
collection; Table 8 and Section 4.1 stating which schema elements actually reached each tool (we found during the
rebuttal that OntoGPT 1.2.0 drops the `prompt` annotations of its LinkML schema, so only field descriptions and
enumerations reached its prompt); the three-level recall table; the guidance-matched, small-model, ablation-QA
and one-attempt rows.

---

## Reviewer dqEG

**W1 (novelty is in the integration; "middle ground" framing).** We agree that attaching instructions to a schema
is not new and say so in Section 5. Our claim is narrower and, we think, still useful: one declarative artifact
that fixes *where* each type is read from (document or chunk contexts), *which* entities can be endpoints of a
relation and at which level, how observations are reconciled, and what graph type results, executed by an engine
whose two stages are derived from it. That executing the schema matters beyond its text is what General response
1 now shows directly: with the full text of the schema given to Neo4j GraphRAG, it reaches OntoGPT's QA level and
stays 0.12 below Wukong [+0.08, +0.16], and the ablation (General response 3) attributes +0.08 to executed
bindings and +0.09 to reconciliation on top of the text. We will tone down the abstract's framing to "a
declarative artifact that couples schema and extraction", and say that the contribution is the language, its
engine and the evaluation. (We also found that OntoGPT received less of the text than Table 8 states; see the
corrections above.)

**W2 (one model, one LLM-drafted schema).** See General response 2 for the smaller model. For the schema without
human correction (also P7tZ Q3): we diffed the LLM draft against the submitted schema field by field. Descriptions,
instructions, regular expressions, required fields, identity policies, contexts and domain text are identical.
The human revision changed two things: the examples of 9 fields, which we replaced because the draft had quoted
values from the gold tables (a run with them would be contaminated, which is why we do not report one), and one
added field, `Player.current_team`, whose effect is the current-team precision (46% with the team on the edge
only, 90% with the field). Under the coverage protocol of Appendix B the draft already finds 889 of 990 gold
cells and 139 of 185 relations against 893–901 and 139–142 for the submitted schema. Its author confirms that
`workspace/` is the untouched draft.

**W3 (generous comparison for schema-free graphs).** Agreed; see General response 4. Under the "form a query
could retrieve" criterion the schema-free graphs hold about half of the gold values, and none in a typed field.

**W4 and Q2 (questions the schema author did not anticipate).** The schema was written for the gold tables'
content by design, as the reviewer notes; the 132 benchmark questions were not consulted. To test questions the
author could not anticipate we built a held-out set of 25 questions, written by a language model from the article
titles and six sample articles, seeing neither the gold tables, the question list nor the schema, and frozen before
any run. Their gold was extracted per article with verbatim quotes (one call per article, with no access to the
questions, the schema or any graph), checked by quote occurrence, and cross-checked against the benchmark's own
tables: 460 of 501 shared cells agree, the disagreements being the benchmark's one non-NBA club per player and
other census figures; two gold errors were found and corrected. Unchanged protocol on the existing graphs, three
builds each: Wukong 0.50, OntoGPT 0.43, Neo4j+guidance 0.27, Neo4j 0.22, LlamaIndex+guidance 0.21, LlamaIndex
0.18; paired, Wukong minus OntoGPT +0.06 [+0.01, +0.13] (17/3/5), minus Neo4j+guidance +0.23 [+0.16, +0.30]
(20/5/0), minus LlamaIndex+guidance +0.29 [+0.18, +0.39]. Per question we record whether the submitted schema
expresses it fully (4), partly (11) or not at all (10): Wukong 0.40 / 0.51 / 0.53; the margins are largest where
the schema expresses the question at least partly (over Neo4j+guidance +0.29 [+0.20, +0.39], 11 wins of 11; on
the inexpressible ones +0.18). Caveat, which we will state: when the graph lacks a fact the agent writes values
from its own knowledge into the query (a CASE over team names, a literal list of Eastern teams), in 4–9 of 25
answers per run (1–11 of 101 in the submitted runs); scoring those answers 0, Wukong 0.28, OntoGPT 0.23,
Neo4j+guidance 0.19, Neo4j 0.12, LlamaIndex 0.10, with the margins over OntoGPT (+0.06 [−0.01, +0.13]) and
Neo4j+guidance (+0.09 [−0.05, +0.21]) including 0 and the others not.

**Q1.** Both: smaller model done (General response 2); uncorrected schema answered by the diff above.

**Q3.** General response 4.

**Q4 (which features explain the advantage over OntoGPT).** Two measurements now answer this. Within Wukong
(General response 3), the guidance text is the largest single factor for QA (+0.21), executed bindings add +0.08
(Select +0.26: the article's subject is extracted once at document level and is a candidate endpoint in every
chunk), reconciliation adds +0.09 (Join +0.21, by removing duplicate edges), and validation adds nothing for the
agent (−0.03) while keeping conformance. Across tools (General response 1), giving Neo4j GraphRAG the same text
recovers about 60% of the QA gap and leaves +0.12; OntoGPT, which we found receives only field descriptions and
enumerations, sits at that same level. So: text explains most of the gap to the submitted OntoGPT, and the
execution model (bindings and endpoint candidates, then reconciliation) explains the rest. We will replace the
Table 8 discussion with this breakdown.

**Q5 (numeric fields).** Not in this release: every field value is a string, and the checks are regular
expressions and closed value sets, so a format or a unit can be enforced ("digits only", "YYYY/M/D") but not a
range or a unit conversion. Merge strategies are `keep`, `replace`, `longest`, `shortest`. Typed values and range
checks are the natural next step and we will list them in Limitations.

---

## Reviewer a5f6

**W1 (confounded NBA baselines; ontology-only Text2KGBench).** The controlled run the reviewer asks for is
General response 1: with the schema's text in their descriptions and prompts, Neo4j GraphRAG reaches 97 / 95 / 93
(entities / relations / attributes F1) and QA 0.32, LlamaIndex 99 / 97 / 46 and 0.21, against Wukong's 98 / 92 /
94 and 0.44; the remaining paired gap is +0.12 [+0.08, +0.16] and +0.23 [+0.18, +0.28]. Wukong s0 (structure only)
in Table 3 terms: entities F1 85, relations F1 10 (precision 5, because every repeated edge counts against the
one-to-one alignment, recall 89), attributes F1 86, single-valued relations 53, value conformance 73, exact
attribute recall 47, 62 split entities, 8,919 edges; QA 0.10 (0.09–0.10 over three builds). The
ontology-only error breakdown is General response 6.

**W2 (reconciliation under-validated; defaults in s0–s3).** General response 3 answers both parts: defaults
(primary-key identity for entities, `none` for relations, merge `keep`), the s3 → s4 QA effect (+0.09 [+0.05,
+0.12], Join +0.21), the same-query replay that places the effect in the graph (+0.078), and the audit showing that
the edge drop is repeated observations, that split entities are the same name variants under the same identity,
and that the wrong-value counts are build variation. Cross-document aliases are indeed not merged: identity is the
normalized key, which the schema's instructions make stable ("full team name, never the nickname"); the residue is
the 8 split entities of 216 (legal vs. common names, hyphens).

**W3 (KARMA, iText2KG; single LLM; narrow QA).** Neither tool takes a target schema, so both are schema-free
comparators next to KGGen. We inspected KARMA's released code: every prompt is written for biomedical literature,
with seven fixed entity categories (drug, disease, gene, protein, chemical, pathway, anatomy) and eight fixed
relation types (treats, inhibits, causes, ...) and no parameter to change them; ingestion removes paragraph breaks
and the summarizer reduces each document to at most 100 words before extraction; the output has no types,
attributes, evidence or source documents. Running it on NBA would mean rewriting its prompts and segmentation,
i.e. a different system, so we report it as not runnable on this corpus. iText2KG we ran as released (version
1.1.0, same algorithm as the 2024 releases; ~800-token sections, incremental build, thresholds 0.7, the paper's
model), and stopped it after 12 of the 216 articles because of what the corpus would cost: the tool extracts
entities and then relations for every ~800-token section and matches each result against the whole graph, so the
12 articles (60 sections) took 384 LLM calls, 657k input and 214k output tokens and 40 minutes, and the corpus
(2,539 sections) projects to about 16,250 calls, 27.8M input and 9.1M output tokens and over 28 hours
sequentially, a lower bound since the matching pass grows with the graph; the paper's Wukong build took 4,447
calls, 6.4M input and 1.1M output tokens and 18 minutes (3.7x the calls, 4.3x the input, 8x the output). We
therefore report the estimate and will include the full run and its Table 3 row upon acceptance. The 12-article
graph also shows what a schema-free build gives to a query writer: 619 entities under 49 labels and 1,577
relations under 358 predicate names, 172 used once; the player-team fact alone appears as played_for (111),
plays_for (37) and signed_with (25), and much of the graph is the articles' own metadata (authors, outlets,
reported_for, published_by). Single LLM: General response 2 and the pending open-weight run.
QA setup: General response 5 for the one-attempt score; the one-article-per-entity structure is also what the
gold tables encode for every system, and the held-out questions (dqEG Q2) address the narrowness in part.

**W4 (locality; "Ontology").** The locality constraint is as the reviewer describes and we will state it: the
candidates for a chunk are the entities observed in that chunk plus the document-level entities of its document,
so a relation between two chunk-level entities that never co-occur is not extracted. On NBA every article's
subject is a document-level entity and therefore a candidate in all of its chunks. The required-field effect is
General response 7: the only required field is the key, and its rejections are a few per ten thousand
observations. "Ontology": agreed; XSchema is a typed property-graph schema with no hierarchies or axioms, and we
will use "schema" throughout and keep "ontology" for the Text2KGBench ontologies.

**W5 (specification inconsistencies).** All five are right and will be fixed: Example 2.1 is in the abstract
syntax of Section 2.1 and will be rewritten in the concrete syntax of Appendix F (`document_collections` with
`context_level`; `source_context_levels` on endpoints); `identity` and `string` are loader aliases of
`primary_key` and will be removed; `NewsArticle` gets its PG-Key; a key field must be declared `required: true`
(the engine refuses the schema otherwise) and the text will say so; PG-Key validity holds under the
`primary_key` policy, which is the only one implemented for entities, and the transpilation emits the key
constraint only then.

**Q1.** General responses 1 and 3. **Q2.** General response 6; open-weight pending. **Q3.** General response 3.
**Q4.** General responses 5 and 7; W3 above.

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
