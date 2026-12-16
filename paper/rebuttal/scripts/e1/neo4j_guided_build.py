"""E1 (rebuttal): neo4j-graphrag 1.22.0 build with the XSchema's textual guidance.

Runs the submitted builder (baselines/neo4j_graphrag_build.py, imported unchanged)
with three replacements, everything else identical (splitter, structured output,
GraphPruning, exact-name resolver, concurrency, retries, failure handling):

  1. build_schema: PropertyType.description = guidance.field_text(field) (description,
     instructions, examples, allowed values, regex, required), RelationshipType.description
     = description + instructions. NodeType.description unchanged (its instructions are
     context-dependent and go into the block below). Labels, properties, constraints,
     patterns and additional_* flags unchanged.
  2. prompt_template: the stock ERExtractionTemplate text verbatim, plus the article's
     guidance block (guidance.article_block, field names only) inserted right after the
     schema. One template per article type; the article type comes from the document id.
  3. LLM wrapper also logs each request (and, with --log-responses, each response) so the
     effective prompts are saved after library interpolation.

    envs/neo4j-graphrag/bin/python ../rebuttal/scripts/e1/neo4j_guided_build.py \
        --data runs/x6-pilot-data --out runs/neo4j-graphrag-guid-s5-pilot \
        --schema workspace-x6-s5/knowledge_model.json --log-responses
"""

import hashlib
import json
import sys
from pathlib import Path

E1 = Path(__file__).resolve().parent
UDA = E1.parents[2] / 'uda-nba'  # scripts/e1 -> paper/uda-nba
sys.path[:0] = [str(UDA / 'baselines'), str(E1)]

import neo4j_graphrag_build as B  # noqa: E402
import guidance as G  # noqa: E402
from neo4j_graphrag.components.schema import GraphSchema  # noqa: E402
from neo4j_graphrag.generation.prompts import ERExtractionTemplate  # noqa: E402

ANCHOR = 'Use only the following node and relationship types (if provided):\n{schema}\n'
LOG = {'requests': None, 'responses': False}
TEMPLATES: dict[str, ERExtractionTemplate] = {}
NATIVE_BUILD_SCHEMA = B.build_schema


def guided_schema(km: dict) -> GraphSchema:
    base = NATIVE_BUILD_SCHEMA(km).model_dump()
    ents, rels = km['entity_types'], km['relationship_types']
    for nt in base['node_types']:
        et = ents[nt['label']]
        inv = {B.tool_prop_name(et, f): f for f in et['fields']}
        for p in nt['properties']:
            p['description'] = G.field_text(et['fields'][inv[p['name']]])
    for rt in base['relationship_types']:
        r = rels[rt['label']]
        rt['description'] = G.relation_type_text(r)
        for p in rt['properties']:
            p['description'] = G.field_text(r['fields'][p['name']])
    for k in ('node_types', 'relationship_types'):  # deprecated field, re-set by the validator from constraints
        for t in base[k]:
            for p in t['properties']:
                p.pop('required', None)
    return GraphSchema.model_validate(base)


def make_templates(km: dict) -> None:
    stock = ERExtractionTemplate.DEFAULT_TEMPLATE
    assert stock.count(ANCHOR) == 1
    for art in G.ARTICLE_COLLECTION:
        et_of = km['entity_types']
        block = G.article_block(km, art, ent_label=str, rel_label=str,
                                prop_name=lambda t, f: B.tool_prop_name(et_of[t], f), with_field_guidance=False)
        esc = block.replace('{', '{{').replace('}', '}}')
        TEMPLATES[art] = ERExtractionTemplate(template=stock.replace(ANCHOR, ANCHOR + '\n' + esc + '\n'))


class GuidedExtractor(B.CountingExtractor):
    async def extract_for_chunk(self, schema, examples, chunk):
        # one extractor per document (B.process_doc), so this is constant per instance
        self.prompt_template = TEMPLATES[chunk.metadata['doc'].split('/')[0]]
        return await super().extract_for_chunk(schema, examples, chunk)


class LoggingLLM(B.UsageOpenAILLM):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        inner = self.async_client.chat.completions.create

        async def wrapped(*args, **kwargs):
            resp = await inner(*args, **kwargs)
            if LOG['requests']:
                rec = {'messages': kwargs.get('messages'), 'model': kwargs.get('model'),
                       'response_format': str(kwargs.get('response_format'))[:200],
                       'other_params': {k: str(v) for k, v in kwargs.items()
                                        if k not in ('messages', 'response_format')}}
                if LOG['responses']:
                    rec['response'] = resp.choices[0].message.content
                with open(LOG['requests'], 'a') as fh:
                    fh.write(json.dumps(rec, ensure_ascii=False) + '\n')
            return resp

        self.async_client.chat.completions.create = wrapped


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def main() -> None:
    argv = sys.argv[1:]
    log_responses = '--log-responses' in argv
    argv = [a for a in argv if a != '--log-responses']
    if '--model' in argv:  # E4 (rebuttal): another extraction model; non-reasoning models get no reasoning_effort
        i = argv.index('--model')
        B.MODEL = argv[i + 1]
        B.MODEL_PARAMS = {} if B.MODEL.startswith('gpt-4') else B.MODEL_PARAMS
        argv = argv[:i] + argv[i + 2:]
    out = Path(argv[argv.index('--out') + 1])
    schema_path = Path(argv[argv.index('--schema') + 1]).resolve()
    km = json.loads(schema_path.read_text())
    make_templates(km)

    out.mkdir(parents=True, exist_ok=True)
    pdir = out / 'prompts'
    pdir.mkdir(exist_ok=True)
    for art, t in TEMPLATES.items():
        (pdir / f'template_{art}.txt').write_text(t.template)
    LOG['requests'] = out / 'requests.jsonl'
    LOG['responses'] = log_responses

    B.build_schema, B.CountingExtractor, B.UsageOpenAILLM = guided_schema, GuidedExtractor, LoggingLLM
    sys.argv = [sys.argv[0]] + argv
    B.asyncio.run(B.main())

    meta = json.loads((out / 'meta.json').read_text())
    meta['tool'] = 'neo4j-graphrag + E1 guidance'
    meta['e1_guidance'] = {
        'builder': 'paper/rebuttal/scripts/e1/neo4j_guided_build.py wrapping baselines/neo4j_graphrag_build.py (unchanged)',
        'schema_descriptions': 'PropertyType.description = guidance.field_text; RelationshipType.description = '
                               'description + instructions; NodeType.description unchanged',
        'prompt_template': 'stock ERExtractionTemplate + guidance.article_block after {schema}; prompts/template_<article>.txt',
        'article_type': 'told (from document id); binding information given as text, not enforced',
        'enforcement': 'none added: options/regex/applicability are prompt text only',
        'template_sha': {a: sha(t.template) for a, t in TEMPLATES.items()},
        'guidance_py_sha': sha((E1 / 'guidance.py').read_text()),
        'knowledge_model_sha': sha(schema_path.read_text()),
        'requests_logged': str(LOG['requests']), 'responses_logged': log_responses,
    }
    meta['settings']['extractor']['prompt_template'] = 'ERExtractionTemplate default text + E1 guidance block'
    (out / 'meta.json').write_text(json.dumps(meta, indent=2))


if __name__ == '__main__':
    main()
