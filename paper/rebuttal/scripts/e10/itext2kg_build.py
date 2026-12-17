"""Build an iText2KG knowledge graph over the UDA-Bench NBA corpus, incrementally, one document at a time.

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
- Run: sequential, one process, under `caffeinate -i -s` so the machine does not idle-sleep; every API call has a
  timeout (LLM 180 s, embeddings 60 s) and is retried by the SDK, after a first attempt hung on a lost connection.
- Provenance: iText2KG keeps none. For each document we record the entities that are new after it and the endpoints
  of the relations it added (docs/<key>.json), which gives the entity-to-article links the support checks need.

Outputs in --out: graph/nodes.jsonl, graph/edges.jsonl (untyped: name and LLM label per entity; predicate per
edge), graph.pkl (the KnowledgeGraph), docs/*.json, usage.jsonl, meta.json, mapping.md.
"""
import argparse
import asyncio
import json
import logging
import pickle
import re
import sys
import threading
import time
from pathlib import Path

import tiktoken
from langchain_core.callbacks import BaseCallbackHandler
from langchain_openai import ChatOpenAI
from openai import AsyncOpenAI

from itext2kg import iText2KG
from itext2kg.itext2kg_star.models.knowledge_graph import KnowledgeGraph

TYPES = ('player', 'team', 'city', 'owner')
MODEL, EFFORT, EMBED = 'gpt-5.6-luna', 'low', 'text-embedding-3-small'
TARGET_TOKENS = 800
# Per-call timeouts (seconds). LangChain's default is none, so a connection lost while the machine slept hung the
# first full build for a day (Dec 16, after document 6); the SDK retries a timed-out call (max_retries above).
CALL_TIMEOUT, EMBED_TIMEOUT = 180, 60
log = logging.getLogger('itext2kg_build')


def list_docs(data: Path, collections, limit):
    docs = []
    for t in TYPES:
        if collections and t not in collections:
            continue
        for p in sorted((data / t / t).glob('*.txt'), key=lambda p: int(p.stem)):
            docs.append((f'{t}/{p.stem}', p))
    return docs[:limit] if limit else docs


def sections_of(text: str, enc) -> list[str]:
    """Paragraph-bounded sections of about TARGET_TOKENS tokens; a paragraph longer than that is split at sentences."""
    paras = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
    units = []
    for p in paras:
        if len(enc.encode(p)) <= TARGET_TOKENS:
            units.append(p)
        else:
            units.extend(s for s in re.split(r'(?<=[.!?])\s+', p) if s)
    out, cur, n = [], [], 0
    for u in units:
        k = len(enc.encode(u))
        if cur and n + k > TARGET_TOKENS:
            out.append('\n'.join(cur)); cur, n = [], 0
        cur.append(u); n += k
    if cur:
        out.append('\n'.join(cur))
    return out


class ChatOpenAIJsonSchema(ChatOpenAI):
    """iText2KG calls with_structured_output(schema) with the default method, function calling, which the OpenAI API
    refuses for gpt-5.6-luna together with reasoning_effort on chat completions ("use /v1/responses or set
    reasoning_effort to 'none'"). Structured output through response_format json_schema is accepted, so that is
    forced here; the schemas and prompts of the tool are unchanged."""

    def with_structured_output(self, schema=None, **kwargs):
        kwargs.setdefault('method', 'json_schema')
        kwargs.setdefault('strict', True)
        return super().with_structured_output(schema, **kwargs)


class UsageLog(BaseCallbackHandler):
    """One line per LLM call (LangChain callback) and per embedding call (our embedder)."""

    def __init__(self, path: Path):
        self.path, self.lock, self.stage = path, threading.Lock(), 'generate'
        self.calls = 0

    def write(self, rec):
        with self.lock, self.path.open('a') as fh:
            fh.write(json.dumps({'ts': time.time(), 'stage': self.stage, **rec}) + '\n')

    def on_llm_end(self, response, **kwargs):
        u = (response.llm_output or {}).get('token_usage') or {}
        if not u:
            for g in response.generations:
                for gen in g:
                    um = getattr(getattr(gen, 'message', None), 'usage_metadata', None)
                    if um:
                        u = {'prompt_tokens': um.get('input_tokens', 0), 'completion_tokens': um.get('output_tokens', 0),
                             'completion_tokens_details': {'reasoning_tokens': (um.get('output_token_details') or {}).get('reasoning', 0)},
                             'prompt_tokens_details': {'cached_tokens': (um.get('input_token_details') or {}).get('cache_read', 0)}}
        det = u.get('completion_tokens_details') or {}
        pdet = u.get('prompt_tokens_details') or {}
        self.calls += 1
        self.write({'input': u.get('prompt_tokens', 0), 'cached': pdet.get('cached_tokens', 0) or 0,
                    'output': u.get('completion_tokens', 0), 'reasoning': det.get('reasoning_tokens', 0) or 0})

    def on_llm_error(self, error, **kwargs):
        self.write({'error': str(error)[:300]})


class Embedder:
    """Duck-typed replacement for OpenAIEmbeddings that logs token usage (iText2KG only calls these two methods)."""

    def __init__(self, usage: UsageLog):
        self.client, self.usage = AsyncOpenAI(timeout=EMBED_TIMEOUT), usage

    async def aembed_documents(self, texts):
        if not texts:
            return []
        out = []
        for i in range(0, len(texts), 256):
            r = await self.client.embeddings.create(model=EMBED, input=texts[i:i + 256])
            self.usage.write({'stage': 'embed', 'input': r.usage.prompt_tokens, 'output': 0, 'n': len(texts[i:i + 256])})
            out.extend(d.embedding for d in r.data)
        return out

    async def aembed_query(self, text):
        return (await self.aembed_documents([text]))[0]


def snapshot(kg):
    ents = {(e.name, e.label) for e in kg.entities}
    rels = {(r.startEntity.name, r.startEntity.label, r.name, r.endEntity.name, r.endEntity.label) for r in kg.relationships}
    return ents, rels


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--limit', type=int, default=0, help='first N documents (pilot)')
    ap.add_argument('--collections', nargs='*', default=None)
    ap.add_argument('--ent-threshold', type=float, default=0.7)
    ap.add_argument('--rel-threshold', type=float, default=0.7)
    args = ap.parse_args()
    out = args.out
    for d in ('graph', 'docs'):
        (out / d).mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s',
                        handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(out / 'build.log')])
    logging.getLogger('httpx').setLevel(logging.WARNING)
    usage = UsageLog(out / 'usage.jsonl')
    llm = ChatOpenAIJsonSchema(model=MODEL, temperature=1, reasoning_effort=EFFORT, disabled_params={'parallel_tool_calls': None},
                     max_retries=3, timeout=CALL_TIMEOUT, callbacks=[usage])
    it = iText2KG(llm_model=llm, embeddings_model=Embedder(usage))
    enc = tiktoken.get_encoding('cl100k_base')

    state_file = out / 'state.pkl'
    if state_file.exists():
        state = pickle.loads(state_file.read_bytes())
        kg, done, failed, elapsed = state['kg'], state['done'], state['failed'], state['elapsed']
        log.info('resuming: %d documents done, %d failed', len(done), len(failed))
    else:
        kg, done, failed, elapsed = None, [], [], 0.0
    docs = list_docs(args.data, args.collections, args.limit)
    t_run = time.time()
    for i, (key, path) in enumerate(docs, 1):
        if key in done or key in failed:
            continue
        secs = sections_of(path.read_text(errors='replace'), enc)
        e0, r0 = snapshot(kg) if kg else (set(), set())
        t0 = time.time()
        try:
            kg = await it.build_graph(sections=secs, existing_knowledge_graph=kg,
                                      ent_threshold=args.ent_threshold, rel_threshold=args.rel_threshold)
        except Exception as ex:  # noqa: BLE001  a document that fails after the tool's retries is recorded and skipped
            log.error('document %s failed: %s', key, str(ex)[:300])
            failed.append(key)
            continue
        e1, r1 = snapshot(kg)
        new_rels = r1 - r0
        doc_entities = (e1 - e0) | {(r[0], r[1]) for r in new_rels} | {(r[3], r[4]) for r in new_rels}
        (out / 'docs' / (key.replace('/', '_') + '.json')).write_text(json.dumps({
            'key': key, 'sections': len(secs), 'secs': round(time.time() - t0, 1),
            'entities': sorted(doc_entities), 'relations': sorted(new_rels)}, ensure_ascii=False))
        done.append(key)
        elapsed += time.time() - t0
        state_file.write_bytes(pickle.dumps({'kg': kg, 'done': done, 'failed': failed, 'elapsed': elapsed}))
        log.info('%d/%d %s: %d sections, %.0fs; graph %d entities, %d relations; %d LLM calls so far',
                 i, len(docs), key, len(secs), time.time() - t0, len(kg.entities), len(kg.relationships), usage.calls)

    # export
    if kg is None:
        log.error('no document succeeded; nothing to export')
        return
    docs_of = {}
    for f in (out / 'docs').glob('*.json'):
        d = json.loads(f.read_text())
        for name, label in d['entities']:
            docs_of.setdefault((name, label), set()).add(d['key'])
    ents = {(e.name, e.label) for e in kg.entities}
    for r in kg.relationships:  # an invented endpoint that matched nothing is kept in the relation but not in kg.entities
        ents.add((r.startEntity.name, r.startEntity.label)); ents.add((r.endEntity.name, r.endEntity.label))
    nid = {e: f'{e[0]}|{e[1]}' for e in sorted(ents)}
    with (out / 'graph' / 'nodes.jsonl').open('w') as fh:
        for e, i in nid.items():
            fh.write(json.dumps({'id': i, 'name': e[0], 'type': e[1], 'attrs': {}, 'text': '',
                                 'docs': sorted(docs_of.get(e, []))}, ensure_ascii=False) + '\n')
    with (out / 'graph' / 'edges.jsonl').open('w') as fh:
        for r in kg.relationships:
            fh.write(json.dumps({'src': nid[(r.startEntity.name, r.startEntity.label)], 'dst': nid[(r.endEntity.name, r.endEntity.label)],
                                 'label': r.name, 'props': {}}, ensure_ascii=False) + '\n')
    (out / 'graph.pkl').write_bytes(pickle.dumps(kg))
    meta = {'tool': 'itext2kg 1.1.0 (840aba2), class iText2KG', 'model': MODEL, 'reasoning_effort': EFFORT,
            'embeddings': EMBED, 'ent_threshold': args.ent_threshold, 'rel_threshold': args.rel_threshold,
            'sections': f'paragraph-bounded, ~{TARGET_TOKENS} tokens, no overlap', 'n_docs': len(docs),
            'done': len(done), 'failed_docs': failed, 'wall_time_s': round(elapsed, 1),
            'entities': len(nid), 'relations': len(kg.relationships), 'llm_calls_this_process': usage.calls}
    (out / 'meta.json').write_text(json.dumps(meta, indent=2))
    (out / 'mapping.md').write_text(__doc__)
    log.info('done: %s', meta)


if __name__ == '__main__':
    asyncio.run(main())
