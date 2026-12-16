"""E2: M1 QA on one ablation build, with the submitted Wukong agent (paper/uda-nba/m1/sys_wukong.py, unchanged).

Two additions around the unchanged harness:
  1. Schema text: if the build has no document-level provenance (no ExtractedFrom link to a whole article, as in
     s0, whose core binding extracts at chunk level only), the line describing ExtractedFrom as "the subject of
     that article" is left out, so the agent sees only the structure this graph has (author decision, 2026-12-16).
     Builds with article-level links get the harness's text unchanged.
  2. CSV dialect: every COPY gets auto_detect=false (RFC 4180 quoting, as Python's csv module writes it). Kuzu
     0.11 otherwise guesses the dialect from the first rows; in s1 r3 the only quoted value (a free-text tenure
     "1999–2004, 2005–2011") comes after 2,687 unquoted rows, the guess has no quote character, and the load
     fails. Loads that succeeded under the guess are unaffected (a wrong guess fails loudly, never silently).
  3. Multiplicity check: after loading, the row count of every Kuzu node and relationship table is compared with
     the export CSV; the run stops if any differ (nothing may be deduplicated on import).

Run from paper/uda-nba/m1 with the M1 harness environment, M1_ROOT and UDA_BENCH set:
    ../envs/m1-harness/bin/python ../../rebuttal/scripts/e2/qa_variant.py --run ../runs/x6-s0-r1 \
        --name abl_s0_r1 --today 2026-10-14
"""

import csv
import json
import sys
from pathlib import Path

M1 = Path.cwd()
sys.path.insert(0, str(M1))
import sys_wukong as W  # noqa: E402

SUBJECT_LINE = '- (:Player|Team|City|Owner)-[:ExtractedFrom]->(:Document):'
native_schema_text, native_load = W.schema_text, W.load_graph
_native_execute = W.kuzu.Connection.execute


def _execute(self, query, *a, **kw):
    if isinstance(query, str) and query.lstrip().upper().startswith('COPY ') and '(header=true' in query:
        query = query.replace('(header=true', '(header=true, auto_detect=false', 1)
    return _native_execute(self, query, *a, **kw)


W.kuzu.Connection.execute = _execute
STATE = {}


def doc_level_links(run: Path) -> int:
    ex = run / 'exports' / 'neo4j'
    docs = {r['_id:ID'] for r in csv.DictReader((ex / 'entities' / 'Document.csv').open())}
    return sum(r[':END_ID'] in docs for r in csv.DictReader((ex / 'relationships' / 'ExtractedFrom.csv').open()))


def schema_text(km):
    text = native_schema_text(km)
    if STATE['doc_links'] == 0:
        lines = text.split('\n')
        i = next(i for i, l in enumerate(lines) if l.startswith(SUBJECT_LINE))
        j = i + 1
        while j < len(lines) and lines[j].startswith(' '):  # wrapped continuation, if any
            j += 1
        text = '\n'.join(lines[:i] + lines[j:])
    return text


def csv_rows(p: Path) -> int:
    with p.open() as f:
        return sum(1 for _ in csv.reader(f)) - 1


def load_graph(km):
    conn = native_load(km)
    ex = W.RUN / 'exports' / 'neo4j'
    check = {}
    for name in km['entity_types']:
        check[name] = (csv_rows(ex / 'entities' / f'{name}.csv'), f'MATCH (n:{name}) RETURN count(n)')
    for name in km['relationship_types']:
        check[name] = (csv_rows(ex / 'relationships' / f'{name}.csv'), f'MATCH ()-[r:{name}]->() RETURN count(r)')
    out = {}
    for name, (n_csv, q) in check.items():
        n_db = conn.execute(q).get_next()[0]
        out[name] = {'csv': n_csv, 'kuzu': n_db}
        if n_csv != n_db:
            raise SystemExit(f'multiplicity check failed for {name}: csv {n_csv}, kuzu {n_db}')
    STATE['load_check'] = out
    return conn


def main() -> int:
    run = Path(sys.argv[sys.argv.index('--run') + 1])
    name = sys.argv[sys.argv.index('--name') + 1]
    STATE['doc_links'] = doc_level_links(run)
    W.schema_text, W.load_graph = schema_text, load_graph
    if '--reload' not in sys.argv:
        sys.argv.append('--reload')  # always rebuild, so the multiplicity check runs
    rc = W.main()
    meta = {'run': str(run.resolve()), 'doc_level_links': STATE['doc_links'],
            'subject_line_dropped': STATE['doc_links'] == 0, 'load_check': STATE.get('load_check')}
    d = W.WORK / 'e2_meta'
    d.mkdir(exist_ok=True)
    (d / f'{name}.json').write_text(json.dumps(meta, indent=1))
    return rc


if __name__ == '__main__':
    sys.exit(main())
