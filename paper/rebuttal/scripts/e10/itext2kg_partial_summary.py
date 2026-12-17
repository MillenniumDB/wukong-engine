"""Summarize a stopped iText2KG build (E10): what was built, what it cost, and what the whole corpus would take.

    envs/itext2kg/bin/python scripts/e10/itext2kg_partial_summary.py --run runs/itext2kg-full --data <docs dir> --builder baselines/itext2kg_build.py

Reads the builder's checkpoint (state.pkl: graph, documents done) and usage.jsonl, exports the partial graph in the
common format (graph/nodes.jsonl, graph/edges.jsonl, same ids as the builder) and writes partial_summary.json with
the token counts per section and their projection to the corpus. No LLM call.
"""
import argparse, collections, importlib.util, json, pickle, sys
from pathlib import Path

import tiktoken

ap = argparse.ArgumentParser()
ap.add_argument('--run', required=True, type=Path)
ap.add_argument('--data', required=True, type=Path)
ap.add_argument('--builder', required=True, type=Path)
a = ap.parse_args()
spec = importlib.util.spec_from_file_location('builder', a.builder)
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)

state = pickle.loads((a.run / 'state.pkl').read_bytes())
kg, done = state['kg'], state['done']
enc = tiktoken.get_encoding('cl100k_base')
docs = b.list_docs(a.data, None, 0)
per = {k: len(b.sections_of(p.read_text(errors='replace'), enc)) for k, p in docs}
sec_done = sum(per[k] for k in done); sec_all = sum(per.values())

u = collections.Counter(); errors = 0
for line in (a.run / 'usage.jsonl').read_text().splitlines():
    r = json.loads(line)
    if 'error' in r:
        errors += 1; continue
    if r['stage'] == 'embed':
        u['embed_calls'] += 1; u['embed_tokens'] += r['input']
    else:
        u['llm_calls'] += 1; u['input'] += r['input']; u['cached'] += r.get('cached', 0) or 0
        u['output'] += r['output']; u['reasoning'] += r.get('reasoning', 0) or 0
scale = sec_all / sec_done
proj = {k: round(u[k] * scale) for k in ('llm_calls', 'input', 'output', 'embed_calls', 'embed_tokens')}
wall = state['elapsed']

labels = collections.Counter(e.label for e in kg.entities)
preds = collections.Counter(r.name for r in kg.relationships)
pt = collections.Counter(r.name for r in kg.relationships if r.startEntity.label == 'Person' and r.endEntity.label in ('Organization', 'Team'))

# export the partial graph (same scheme as the builder's final export)
docs_of = {}
for f in (a.run / 'docs').glob('*.json'):
    d = json.loads(f.read_text())
    for name, label in d['entities']:
        docs_of.setdefault((name, label), set()).add(d['key'])
ents = {(e.name, e.label) for e in kg.entities}
for r in kg.relationships:
    ents.add((r.startEntity.name, r.startEntity.label)); ents.add((r.endEntity.name, r.endEntity.label))
nid = {e: f'{e[0]}|{e[1]}' for e in sorted(ents)}
out = a.run / 'partial'; (out / 'graph').mkdir(parents=True, exist_ok=True)
with (out / 'graph' / 'nodes.jsonl').open('w') as fh:
    for e, i in nid.items():
        fh.write(json.dumps({'id': i, 'name': e[0], 'type': e[1], 'attrs': {}, 'text': '', 'docs': sorted(docs_of.get(e, []))}, ensure_ascii=False) + '\n')
with (out / 'graph' / 'edges.jsonl').open('w') as fh:
    for r in kg.relationships:
        fh.write(json.dumps({'src': nid[(r.startEntity.name, r.startEntity.label)], 'dst': nid[(r.endEntity.name, r.endEntity.label)],
                             'label': r.name, 'props': {}}, ensure_ascii=False) + '\n')

summary = {
    'tool': 'itext2kg 1.1.0 (840aba2), class iText2KG; gpt-5.6-luna low effort; text-embedding-3-small',
    'documents_done': done, 'n_documents_done': len(done), 'n_documents_corpus': len(docs),
    'sections_done': sec_done, 'sections_corpus': sec_all,
    'sections_per_collection': {c: sum(v for k, v in per.items() if k.startswith(c + '/')) for c in b.TYPES},
    'largest_documents_sections': sorted(per.items(), key=lambda kv: -kv[1])[:6],
    'usage_done': dict(u), 'usage_error_lines': errors,
    'wall_time_s': round(wall), 'seconds_per_section': round(wall / sec_done, 1),
    'projection_corpus': {**proj, 'hours_sequential_at_current_speed': round(sec_all * wall / sec_done / 3600, 1),
                          'note': 'linear in sections; a lower bound, since the matching pass runs over the whole graph for every section and the graph grows'},
    'wukong_paper_build_for_comparison': {'llm_calls': 4447, 'input': 6_400_000, 'output': 1_100_000, 'wall_time_min': 18,
                                          'source': 'paper/uda-nba/report/uda_nba_report.tex, tab:cost'},
    'graph': {'entities': len(kg.entities), 'distinct_labels': len(labels), 'top_labels': labels.most_common(12),
              'relations': len(kg.relationships), 'distinct_predicates': len(preds), 'predicates_used_once': sum(1 for v in preds.values() if v == 1),
              'top_predicates': preds.most_common(15), 'person_to_organization_or_team_predicates': pt.most_common(12)},
}
(out / 'partial_summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False))
print(json.dumps({k: summary[k] for k in ('n_documents_done', 'sections_done', 'sections_corpus', 'usage_done', 'wall_time_s', 'seconds_per_section', 'projection_corpus')}, indent=1))
print('graph', {k: v for k, v in summary['graph'].items() if not k.startswith('top') and 'predicates_' not in k or k == 'predicates_used_once'})
