"""E1 (rebuttal): LlamaIndex SchemaLLMPathExtractor build with the XSchema's textual guidance.

Runs the submitted builder (baselines/llamaindex_build.py, imported unchanged) with
one replacement: the extractor gets extract_prompt = the stock
DEFAULT_SCHEMA_PATH_EXTRACT_PROMPT text verbatim plus a {guidance} variable, filled
per chunk with guidance.article_block(..., with_field_guidance=True) for the chunk's
article type (from the document id). The block carries an explicit type -> field
mapping because the tool's property list is one flat union shared by all types.

Unchanged: kg_schema_cls (typed properties, native Field descriptions), kg_validation_schema,
strict pruning, SentenceSplitter(1024, 20), max_triplets_per_chunk=10, name-only node ids,
SimplePropertyGraphStore, error handling and counters, LLM settings. _aextract is the
stock method (llama-index-core 0.14.25) with the extra `guidance` prompt variable.

    envs/llamaindex/bin/python ../rebuttal/scripts/e1/llamaindex_guided_build.py \
        --data runs/x6-pilot-data --out runs/llamaindex-guid-s5-pilot \
        --schema workspace-x6-s5/knowledge_model.json --log-responses
"""

import hashlib
import json
import logging
import sys
from pathlib import Path

E1 = Path(__file__).resolve().parent
UDA = E1.parents[2] / 'uda-nba'  # scripts/e1 -> paper/uda-nba
sys.path[:0] = [str(UDA / 'baselines'), str(E1)]

import llamaindex_build as B  # noqa: E402
import guidance as G  # noqa: E402
from llama_index.core.indices.property_graph.transformations import schema_llm as S  # noqa: E402
from llama_index.core.instrumentation import get_dispatcher  # noqa: E402
from llama_index.core.instrumentation.event_handlers import BaseEventHandler  # noqa: E402
from llama_index.core.instrumentation.events.llm import LLMChatEndEvent  # noqa: E402
from llama_index.core.prompts import PromptTemplate  # noqa: E402
from llama_index.core.schema import MetadataMode  # noqa: E402

STOCK = S.DEFAULT_SCHEMA_PATH_EXTRACT_PROMPT.template
ANCHOR = 'extracted paths.s\n'
assert STOCK.count(ANCHOR) == 1
GUIDED_TEMPLATE = STOCK.replace(ANCHOR, ANCHOR + '{guidance}\n')
BLOCKS: dict[str, str] = {}
stock_logger = logging.getLogger(S.__name__)  # B.ErrorCounter listens here


class GuidedExtractor(B.TypedSchemaLLMPathExtractor):
    def __init__(self, *a, **kw):
        super().__init__(*a, extract_prompt=PromptTemplate(GUIDED_TEMPLATE), **kw)

    async def _aextract(self, node):
        try:
            node = await self._stock_aextract_with_guidance(node)
        except Exception as e:  # noqa: BLE001  (same as B.TypedSchemaLLMPathExtractor._aextract)
            B.STATS['chunks_error'] += 1
            B.STATS['errors'].append(f'{node.ref_doc_id}: {type(e).__name__}: {e}'[:500])
            node.metadata[S.KG_NODES_KEY] = []
            node.metadata[S.KG_RELATIONS_KEY] = []
        B.STATS['chunks_extracted'] += 1
        if not node.metadata.get(S.KG_RELATIONS_KEY):
            B.STATS['chunks_empty'] += 1
        return node

    async def _stock_aextract_with_guidance(self, node):
        """SchemaLLMPathExtractor._aextract (0.14.25) + guidance=... in the prompt call."""
        text = node.get_content(metadata_mode=MetadataMode.LLM)
        try:
            kg_schema = await self.llm.astructured_predict(
                self.kg_schema_cls,
                self.extract_prompt,
                text=text,
                max_triplets_per_chunk=self.max_triplets_per_chunk,
                guidance=BLOCKS[node.ref_doc_id.split('/')[0]],
            )
            triplets = self._prune_invalid_triplets(kg_schema)
        except (ValueError, TypeError, AttributeError) as e:
            stock_logger.error(f'Error during extraction: {e!s}', exc_info=True)
            if self.raise_on_error:
                raise
            triplets = []

        existing_nodes = node.metadata.pop(S.KG_NODES_KEY, [])
        existing_relations = node.metadata.pop(S.KG_RELATIONS_KEY, [])
        metadata = node.metadata.copy()
        for subj, rel, obj in triplets:
            subj.properties.update(metadata)
            obj.properties.update(metadata)
            rel.properties.update(metadata)
            existing_relations.append(rel)
            existing_nodes.append(subj)
            existing_nodes.append(obj)
        node.metadata[S.KG_NODES_KEY] = existing_nodes
        node.metadata[S.KG_RELATIONS_KEY] = existing_relations
        return node


class RequestLog(BaseEventHandler):
    path: str
    responses: bool = False

    @classmethod
    def class_name(cls) -> str:
        return 'RequestLog'

    def handle(self, event, **kwargs):
        if not isinstance(event, LLMChatEndEvent):
            return
        rec = {'messages': [{'role': str(m.role.value), 'content': m.content} for m in event.messages]}
        if self.responses and event.response is not None:
            rec['response'] = event.response.message.content
        with open(self.path, 'a') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def main() -> None:
    argv = sys.argv[1:]
    log_responses = '--log-responses' in argv
    argv = [a for a in argv if a != '--log-responses']
    out = Path(argv[argv.index('--out') + 1])
    schema_path = Path(argv[argv.index('--schema') + 1]).resolve()
    km = json.loads(schema_path.read_text())
    kf = {t: e['primary_key'] for t, e in km['entity_types'].items()}
    for art in G.ARTICLE_COLLECTION:
        BLOCKS[art] = G.article_block(km, art, ent_label=B.upper, rel_label=B.upper,
                                      prop_name=lambda t, f: 'name' if f == kf[t] else f,
                                      with_field_guidance=True)
    out.mkdir(parents=True, exist_ok=True)
    pdir = out / 'prompts'
    pdir.mkdir(exist_ok=True)
    (pdir / 'extract_prompt_template.txt').write_text(GUIDED_TEMPLATE)
    for art, b in BLOCKS.items():
        (pdir / f'guidance_{art}.txt').write_text(b)
    req = out / 'requests.jsonl'
    req.unlink(missing_ok=True)
    get_dispatcher().add_event_handler(RequestLog(path=str(req), responses=log_responses))

    B.TypedSchemaLLMPathExtractor = GuidedExtractor
    sys.argv = [sys.argv[0]] + argv
    B.main()

    meta = json.loads((out / 'meta.json').read_text())
    meta['tool'] = 'llama-index SchemaLLMPathExtractor + PropertyGraphIndex + E1 guidance'
    meta['settings']['extract_prompt'] = 'stock DEFAULT_SCHEMA_PATH_EXTRACT_PROMPT text + {guidance} (prompts/)'
    meta['e1_guidance'] = {
        'builder': 'paper/rebuttal/scripts/e1/llamaindex_guided_build.py wrapping baselines/llamaindex_build.py (unchanged)',
        'prompt': 'stock text + per-article guidance block with explicit type->field mapping and field guidance',
        'native_slots': 'unchanged (property Field descriptions = field descriptions, flat union)',
        'article_type': 'told (from document id); binding information given as text, not enforced',
        'enforcement': 'none added: options/regex/applicability are prompt text only',
        'template_sha': sha(GUIDED_TEMPLATE),
        'block_sha': {a: sha(b) for a, b in BLOCKS.items()},
        'guidance_py_sha': sha((E1 / 'guidance.py').read_text()),
        'knowledge_model_sha': sha(schema_path.read_text()),
        'requests_logged': str(req), 'responses_logged': log_responses,
    }
    (out / 'meta.json').write_text(json.dumps(meta, indent=1))


if __name__ == '__main__':
    main()
