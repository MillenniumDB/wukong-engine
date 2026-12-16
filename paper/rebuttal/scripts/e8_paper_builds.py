"""E8 on the paper's three NBA builds (runs/x6-s5-r{1,2,3}): every validation rejection, traced through the raw
model response stored in the staging DB (extraction_jobs.raw_response + entity_id_mapping) to the final graph.

For each rejected observation:
  - Owner/Player with a missing name (object rejected): is the object empty (no field at all), and does the same
    context have other accepted objects of that type?
  - PlaysFor with a missing tenure / an invalid endpoint (object rejected): the (player, team) endpoints, whether the
    final graph still has a PlaysFor edge between them from another observation, and whether the pair is a gold
    plays_for fact (player matched to a gold player, team name among its gold teams, normalized).
  - value rejected by regex: the value and whether the final entity has that field from another observation.
Denominators: entity observations accepted (entity_provenance rows) and relationship observations accepted
(relationship_provenance rows), extraction jobs.

    cd paper/uda-nba && envs/graphrag/bin/python ../rebuttal/scripts/e8_paper_builds.py \
        > ../rebuttal/e8_rejections/nba_luna_paper_builds.txt
"""

import csv
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

UDA = Path(__file__).resolve().parents[2] / 'uda-nba'
sys.path.insert(0, str(UDA))
import e1_analysis as A  # noqa: E402

KM = json.loads((UDA / 'workspace-x6-s5' / 'knowledge_model.json').read_text())


def export_maps(run: Path):
    ex = run / 'exports' / 'neo4j'
    by_content, names, types = {}, {}, {}
    for t in KM['entity_types']:
        key = KM['entity_types'][t]['primary_key']
        for r in csv.DictReader((ex / 'entities' / f'{t}.csv').open()):
            by_content[r['_content_id:string']] = r['_id:ID']
            names[r['_id:ID']] = r.get(f'{key}:string') or ''
            types[r['_id:ID']] = t
    pf = {(r[':START_ID'], r[':END_ID']) for r in csv.DictReader((ex / 'relationships' / 'PlaysFor.csv').open())}
    return by_content, names, types, pf


def main() -> None:
    gold = A.load_gold()
    gold_pf = {}
    for g in gold:
        if g['kind'] == 'player':
            for n in g['names']:
                gold_pf[A.norm(n)] = {A.norm(t) for t in g['rels'].get('plays_for', [])}
    for r in (1, 2, 3):
        run = UDA / 'runs' / f'x6-s5-r{r}'
        db = sqlite3.connect(run / 'staging' / 'extraction.db')
        by_content, names, types, pf = export_maps(run)
        n_ent_obs = db.execute('select count(*) from entity_provenance').fetchone()[0]
        n_rel_obs = db.execute('select count(*) from relationship_provenance').fetchone()[0]
        jobs = dict(db.execute('select job_type, count(*) from extraction_jobs group by 1').fetchall())
        print(f'== {run.name}: jobs {jobs}; accepted observations: entities {n_ent_obs}, relationships {n_rel_obs}')
        rows = db.execute('select r.rejection_scope, r.rejection_reason, r.type_name, r.field_name, r.rejection_count, '
                          'j.job_type, j.context_level, j.raw_response, j.entity_id_mapping from extraction_rejections r '
                          'join extraction_jobs j on j.job_id = r.job_id').fetchall()
        tally = Counter()
        seen_jobs = set()
        for scope, reason, tname, field, cnt, jtype, level, raw, mapping in rows:
            tally[(scope, reason, tname, field)] += cnt
            resp = json.loads(raw) if raw else {}
            if jtype == 'ENTITY_EXTRACTION' and scope == 'OBJECT':
                objs = [o for o in resp.get('entities', []) if o.get('_entity_type') == tname]
                bad = [o for o in objs if not o.get(field)]
                empty = sum(1 for o in bad if not any(v for k, v in o.items() if not k.startswith('_')))
                print(f'  {reason} {tname}.{field} x{cnt} ({level}): rejected objects with no field at all: {empty}/{len(bad)}; '
                      f'accepted {tname} objects in the same response: {len(objs) - len(bad)}')
            elif jtype == 'ENTITY_EXTRACTION' and scope == 'VALUE':
                ent_key = KM['entity_types'][tname]['primary_key']
                for o in resp.get('entities', []):
                    if o.get('_entity_type') == tname and o.get(field):
                        print(f'  {reason} {tname}.{field} ({level}): value {o[field]!r} of {o.get(ent_key)!r}')
            elif jtype == 'RELATIONSHIP_EXTRACTION' and (raw, mapping) not in seen_jobs:
                seen_jobs.add((raw, mapping))
                emap = json.loads(mapping)
                for o in resp.get('relationships', []):
                    if o.get('_relationship_type') != 'PlaysFor':
                        continue
                    s, t = emap.get(o.get('_source_entity_id')), emap.get(o.get('_target_entity_id'))
                    why = ('MISSING_VALUE tenure' if not o.get('tenure') else
                           'INVALID_ENDPOINT' if not (s and t and s['type'] == 'Player' and t['type'] == 'Team') else None)
                    if why is None:
                        continue
                    if why == 'INVALID_ENDPOINT':
                        print(f'  INVALID_ENDPOINT PlaysFor: source {s and s["type"]} {o.get("_source_entity_id")}, '
                              f'target {t and t["type"]} {o.get("_target_entity_id")}')
                        tally['_traced_invalid'] += 1
                        continue
                    si, ti = by_content.get(s['content']), by_content.get(t['content'])
                    present = (si, ti) in pf
                    pn, tn = names.get(si, '?'), names.get(ti, '?')
                    is_gold = A.norm(tn) in gold_pf.get(A.norm(pn), set())
                    tally['_tenure_present' if present else '_tenure_absent'] += 1
                    tally['_tenure_absent_gold' if (not present and is_gold) else '_'] += 0 if present or not is_gold else 1
                    if not present:
                        print(f'  MISSING tenure, edge absent from the graph: {pn} -> {tn}; gold plays_for: {is_gold}')
        print('  totals: ' + '; '.join(f'{"/".join(str(x) for x in k)} {v}' for k, v in tally.items() if not str(k).startswith('_')))
        print(f'  PlaysFor rejected for missing tenure: edge present in the final graph from another observation '
              f'{tally["_tenure_present"]}, absent {tally["_tenure_absent"]} (of which gold plays_for facts '
              f'{tally["_tenure_absent_gold"]}); invalid endpoints traced {tally["_traced_invalid"]}')


if __name__ == '__main__':
    main()
