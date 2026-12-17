"""E9 gold, step 2: gold tables, attribute descriptions and M1 query files for the 25 held-out questions.

Input: <e9>/raw/*.json from gold_extract.py. A fact enters the gold if its quote occurs in the article
(gold_extract.quote_ok, with '[...]' and '...' as elisions) or, when the quote does not, if its value does: every
list item / the string / the number's digits occur in the article (a year may instead lie inside a span the article
states, 'from 1959 to 1966'; a tenure span, if each of its years occurs). Exceptions, by construction:
  - yes/no facts: 'no' needs no quote (the article states nothing);
  - player.nba_team_count is the length of the checked player.nba_teams list, not the model's count;
  - player.draft_round, when the article states the pick but not the round, is derived for drafts from 2004 on
    (30 teams): pick 1-30 -> 1, 31-60 -> 2; earlier drafts stay null.
Entity names: the benchmark's own name of each article's subject (its gold tables, by document id), so the harness
maps answers to documents exactly as in M1. Team, city and owner references (home city, owner's team, city teams)
are mapped to those names when they match one (normalized, the harness's NameIndex rules); else kept as written.

Corrections found by gold_crosscheck.py (applied after the checks above; CORRECTIONS below):
  - owner 14 (Dolan): his article still lists the New York Liberty among his teams; the Tsai article (owner 7) states
    the 2019 sale of the Liberty to Tsai, so the Liberty is removed from Dolan's row;
  - team 12 (Pacers): the three championships the article lists are ABA titles; the field is NBA championships.

Writes:
  <e9>/bench/Query/Player/{player,team,city,manager}.csv, Player_attributes.json (+ symlinked evaluator)
  <e9>/m1-root/work/{queries.json,questions.json,titles.json}
  <e9>/gold_report.txt (per fact: kept / dropped and why)

    cd paper/uda-nba && envs/m1-harness/bin/python ../rebuttal/scripts/e9/build_gold.py runs/e9
"""

import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
UDA_NBA = HERE.parents[2] / 'uda-nba'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(UDA_NBA / 'm1'))
import gold_extract as G  # noqa: E402

BENCH = UDA_NBA / 'data/bench-u'
SRC = BENCH / 'Query/Player'
TABLE = {'player': 'player', 'team': 'team', 'city': 'city', 'owner': 'manager'}
NAME = {'player': 'name', 'team': 'team_name', 'city': 'city_name', 'manager': 'name'}
SEP = '||'

# value_type: int / float / str / multi_str (the evaluator's comparators); descriptions shown to the QA systems' answer
# meanings come from questions below, these are the evaluator's column metadata
ATTRS = {
    'team': {'home_arena': 'str', 'conference': 'str', 'home_city': 'str', 'founded_year': 'int',
             'nba_championships': 'int', 'championship_years': 'multi_str', 'championships_2020s': 'multi_str',
             'championships_since_2015': 'multi_str'},
    'city': {'state_or_province': 'str', 'population': 'int', 'census_year': 'int', 'nba_teams': 'multi_str'},
    'manager': {'nba_team': 'str', 'principal_business': 'str', 'net_worth_billion_usd': 'float',
                'billionaire': 'str', 'wnba_team': 'str', 'other_professional_teams': 'multi_str',
                'acquisition_year': 'int', 'real_estate_or_investment': 'str'},
    'player': {'nba_teams': 'multi_str', 'nba_team_count': 'int', 'draft_round': 'int', 'draft_year': 'int',
               'draft_position': 'int', 'drafting_team': 'str', 'career_points': 'int', 'position': 'str',
               'bucks_tenure': 'str', 'warriors_tenure': 'str'},
}

MULTI = f' (if several, separate them with " {SEP} ")'
# id -> (structural SQL, meanings of the output columns, in order). Classes and wording: e9_heldout/selected.json.
QUERIES = {
    'h01': ('SELECT team_name, home_arena, conference FROM team;',
            ["the team's full name", "the team's home arena", "the team's conference (Eastern or Western)"]),
    'h02': ('SELECT city_name, state_or_province, nba_teams FROM city;',
            ['the city', 'the state or province the city is in', 'the NBA team based in the city' + MULTI]),
    'h03': ('SELECT name, nba_team, principal_business FROM manager;',
            ["the owner's full name", 'the NBA team the owner owns', "the owner's principal business"]),
    'h04': ('SELECT name, draft_year, draft_position, drafting_team FROM player WHERE draft_round = 1;',
            ["the player's full name", 'the draft year', 'the overall draft position', 'the team that selected the player']),
    'h05': ('SELECT team_name, nba_championships, championship_years FROM team WHERE nba_championships >= 3;',
            ["the team's full name", 'the number of NBA championships', 'the championship years' + MULTI]),
    'h06': ('SELECT city_name, census_year, population FROM city WHERE population >= 500000;',
            ['the city', 'the census year', 'the population in that census']),
    'h07': ("SELECT name, nba_team, net_worth_billion_usd FROM manager WHERE billionaire = 'yes';",
            ["the owner's full name", 'the NBA team the owner owns', "the owner's stated net worth in billions of U.S. dollars"]),
    'h08': ('SELECT name, nba_team_count, nba_teams FROM player WHERE nba_team_count >= 3;',
            ["the player's full name", 'the number of NBA teams the player played for', 'the NBA teams' + MULTI]),
    'h09': ("SELECT team_name, championships_2020s FROM team WHERE championships_2020s IS NOT NULL;",
            ["the team's full name", 'the championship year or years in the 2020s' + MULTI]),
    'h10': ('SELECT conference, COUNT(*) AS team_count FROM team GROUP BY conference;',
            ['the conference (Eastern or Western)', 'the number of teams']),
    'h11': ('SELECT city_name, census_year, population FROM city WHERE population = (SELECT MAX(population) FROM city);',
            ['the city', 'the census year', 'the population in that census']),
    'h12': ('SELECT conference, AVG(founded_year) AS avg_founded_year FROM team GROUP BY conference;',
            ['the conference (Eastern or Western)', 'the average founding year of its teams']),
    'h13': ('SELECT conference, SUM(nba_championships) AS sum_championships FROM team GROUP BY conference;',
            ['the conference (Eastern or Western)', 'the summed NBA championships of its teams']),
    'h14': ('SELECT name, career_points FROM player WHERE career_points = (SELECT MAX(career_points) FROM player);',
            ["the player's full name", 'career NBA points']),
    # h15 asks for the count and the owners; a count without GROUP BY has no key the evaluator can align on, so the
    # owners (and their WNBA team) are scored: the count is the number of rows
    'h15': ('SELECT name, wnba_team FROM manager WHERE wnba_team IS NOT NULL;',
            ["the owner's full name", 'the WNBA team the owner also owns']),
    'h16': ('SELECT team.team_name, city.city_name, city.state_or_province, team.home_arena FROM team '
            'JOIN city ON team.home_city = city.city_name;',
            ["the team's full name", 'the city', 'the state or province', "the team's home arena"]),
    'h17': ('SELECT team.team_name, manager.name, manager.acquisition_year, manager.principal_business FROM team '
            'JOIN manager ON manager.nba_team = team.team_name;',
            ["the team's full name", "the owner's full name", 'the year the owner acquired the team',
             "the owner's principal business"]),
    'h18': ('SELECT name, bucks_tenure, position FROM player WHERE bucks_tenure IS NOT NULL;',
            ["the player's full name", 'the years with the Milwaukee Bucks, first-last (e.g. 2014-2019)',
             "the player's position"]),
    'h19': ('SELECT team.team_name, manager.name, manager.other_professional_teams FROM team '
            'JOIN manager ON manager.nba_team = team.team_name WHERE manager.other_professional_teams IS NOT NULL;',
            ['the NBA team', "the owner's full name", 'the other professional teams the owner owns' + MULTI]),
    'h20': ('SELECT city.city_name, city.state_or_province, team.team_name, team.championship_years FROM team '
            'JOIN city ON team.home_city = city.city_name WHERE team.nba_championships >= 1;',
            ['the city', 'the state or province', "the team's full name", 'the championship years' + MULTI]),
    'h21': ('SELECT team.team_name, city.city_name, team.nba_championships, city.population FROM team '
            'JOIN city ON team.home_city = city.city_name WHERE team.nba_championships >= 2 AND city.population > 500000;',
            ["the team's full name", 'the city', 'the number of NBA championships', "the city's population"]),
    'h22': ('SELECT name, draft_year, draft_position, warriors_tenure FROM player '
            'WHERE draft_round = 1 AND warriors_tenure IS NOT NULL;',
            ["the player's full name", 'the draft year', 'the overall draft position',
             'the years with the Golden State Warriors, first-last (e.g. 2014-2019)']),
    'h23': ("SELECT team.team_name, team.championships_since_2015, manager.name, manager.net_worth_billion_usd FROM team "
            "JOIN manager ON manager.nba_team = team.team_name "
            "WHERE team.championships_since_2015 IS NOT NULL AND manager.billionaire = 'yes';",
            ["the team's full name", 'the championship years since 2015' + MULTI, "the owner's full name",
             "the owner's stated net worth in billions of U.S. dollars"]),
    'h24': ('SELECT city.city_name, city.population, team.team_name, team.nba_championships FROM team '
            'JOIN city ON team.home_city = city.city_name WHERE city.population > 1000000 AND team.nba_championships = '
            '(SELECT MAX(t.nba_championships) FROM team t JOIN city c ON t.home_city = c.city_name WHERE c.population > 1000000);',
            ['the city', "the city's population", "the team's full name", 'the number of NBA championships']),
    'h25': ("SELECT name, nba_team, acquisition_year, principal_business FROM manager "
            "WHERE acquisition_year < 2000 AND real_estate_or_investment = 'yes';",
            ["the owner's full name", 'the NBA team the owner owns', 'the year the owner acquired the team',
             "the owner's business"]),
}


def norm(s) -> str:
    from common import norm_name
    return norm_name(s)


class Names:
    """Benchmark names per table; resolve a written reference to one (exact, then word subset, as NameIndex)."""

    def __init__(self, tables: dict) -> None:
        self.names = {t: list(df[NAME[t]]) for t, df in tables.items()}

    def resolve(self, t: str, s):
        if not s:
            return s
        n = norm(s)
        exact = [x for x in self.names[t] if norm(x) == n]
        if exact:
            return exact[0]
        w = set(n.split())
        part = [x for x in self.names[t] if w and (w <= set(norm(x).split()) or set(norm(x).split()) <= w)]
        return part[0] if len(part) == 1 else s


def in_stated_range(y: str, a: str) -> bool:
    """A year inside a span the article states ('from 1959 to 1966', '1959-1966')."""
    if not re.fullmatch(r'\d{4}', y):
        return False
    for lo, hi in re.findall(r'(\d{4})\s*(?:to|-|through)\s*(\d{4})', a):
        if int(lo) < int(y) < int(hi):
            return True
    return False


def value_in_text(v, text: str) -> bool:
    a = G.norm(text)
    if isinstance(v, list):
        return bool(v) and all(G.norm(str(x)) in a or in_stated_range(str(x), a) for x in v)
    if isinstance(v, str) and re.search(r'\d{4}\s*[-–]', v):  # a tenure span: its years occur in the article
        return all(y in a for y in re.findall(r'\d{4}', v))
    if isinstance(v, (int, float)):
        s = str(int(v)) if float(v) == int(v) else str(v)
        return s in a.replace(',', '')
    return G.norm(str(v)) in a


CORRECTIONS = {  # (kind, id) -> {fact: value}; see the docstring
    ('owner', 14): {'wnba_team': None, 'other_professional_teams': ['New York Rangers', 'Hartford Wolf Pack']},
    ('team', 12): {'championship_years': None},
}


def main() -> None:
    e9 = Path(sys.argv[1])
    G_quote_ok = G.quote_ok

    def quote_ok(q, text):  # also '[...]' as an elision
        return G_quote_ok(q.replace('[...]', '...') if q else q, text)

    gold_names = {t: pd.read_csv(SRC / f'{t}.csv', dtype=str, keep_default_na=False) for t in TABLE.values()}
    names = Names(gold_names)
    report = Counter()
    rows = {t: [] for t in TABLE.values()}
    for f in sorted((e9 / 'raw').glob('*.json')):
        d = json.loads(f.read_text())
        kind, i = d['type'], d['id']
        t = TABLE[kind]
        text = (G.DOCS / kind / kind / f'{i}.txt').read_text()
        g = gold_names[t]
        r = {'ID': i, NAME[t]: g.loc[g['ID'] == str(i), NAME[t]].iloc[0]}
        for k, v in d['facts'].items():
            val, q = v['value'], v['quote']
            if val in (None, '', []):
                r[k] = None
                continue
            if k in ('billionaire', 'real_estate_or_investment') and val == 'no':
                ok, why = True, 'no (needs no quote)'
            elif quote_ok(q, text):
                ok, why = True, 'quote'
            elif value_in_text(val, text):
                ok, why = True, 'value in text'
            else:
                ok, why = False, 'dropped'
            report[(kind, k, why)] += 1
            r[k] = val if ok else None
        for k, v in CORRECTIONS.get((kind, i), {}).items():
            r[k] = v
            report[(kind, k, 'corrected')] += 1
        if kind == 'player':
            r['nba_team_count'] = len(r['nba_teams']) if r.get('nba_teams') else None
            if r.get('draft_round') is None and r.get('draft_position') and (r.get('draft_year') or 0) >= 2004:
                r['draft_round'] = 1 if r['draft_position'] <= 30 else 2 if r['draft_position'] <= 60 else None
                report[(kind, 'draft_round', 'derived from pick')] += r['draft_round'] is not None
            for k in ('nba_teams',):
                r[k] = [names.resolve('team', x) for x in r[k]] if r.get(k) else None
            r['drafting_team'] = names.resolve('team', r.get('drafting_team'))
        if kind == 'team':
            r['home_city'] = names.resolve('city', r.get('home_city'))
            ys = sorted({int(y) for y in r.get('championship_years') or [] if re.fullmatch(r'\d{4}', str(y))})
            r['championship_years'] = [str(y) for y in ys] or None
            r['championships_2020s'] = [str(y) for y in ys if y >= 2020] or None
            r['championships_since_2015'] = [str(y) for y in ys if y >= 2015] or None
            r.pop('owners', None)  # owner-team pairs come from the owner articles (manager.nba_team)
        if kind == 'city':
            r['nba_teams'] = [names.resolve('team', x) for x in r['nba_teams']] if r.get('nba_teams') else None
        if kind == 'owner':
            r['nba_team'] = names.resolve('team', r.get('nba_team'))
            if r.get('billionaire') is None:
                r['billionaire'] = 'no'
            if r.get('real_estate_or_investment') is None:
                r['real_estate_or_investment'] = 'no'
        rows[t].append({k: (SEP.join(v) if isinstance(v, list) else v) for k, v in r.items()})

    qp = e9 / 'bench/Query/Player'
    qp.mkdir(parents=True, exist_ok=True)
    for t, rs in rows.items():
        df = pd.DataFrame(rs).sort_values('ID')
        for c, ty in ATTRS[t].items():
            if ty == 'int' and c in df:
                df[c] = df[c].astype('Int64')
        df.to_csv(qp / f'{t}.csv', index=False)
    attrs = {t: {NAME[t]: {'value_type': 'str', 'usage': 'general', 'modality': 'text', 'is_nullable': False,
                           'description': f'name of the {t}', 'is_fixed': False}} for t in TABLE.values()}
    for t, cols in ATTRS.items():
        for c, ty in cols.items():
            attrs[t][c] = {'value_type': ty, 'usage': 'general', 'modality': 'text', 'is_nullable': True,
                           'description': c.replace('_', ' '), 'is_fixed': False}
    (qp / 'Player_attributes.json').write_text(json.dumps(attrs, indent=1))
    ev = e9 / 'bench/evaluation'
    if not ev.exists():
        os.symlink(BENCH / 'evaluation', ev)

    sys.path.insert(0, str(BENCH))
    from evaluation.tools.sql_parser import SqlParser
    sel = {q['id']: q for q in json.loads((HERE.parents[1] / 'e9_heldout/selected.json').read_text())['questions']}
    queries, questions = [], []
    for qid, (sql, meanings) in QUERIES.items():
        p = SqlParser().parse(sql)
        out = [i.output_name for i in p.select_items]
        pred = [f'{i.table}.{i.column}' if i.table and not i.is_agg else i.output_name for i in p.select_items]
        typ = {'join': 'Join', 'aggregation': 'Agg'}.get(p.query_type, 'Filter' if ' WHERE ' in sql else 'Select')
        assert len(meanings) == len(out), qid
        queries.append({'uid': qid, 'type': typ, 'class': sel[qid]['type'], 'sql': sql, 'output_columns': out,
                        'primary_keys': p.primary_keys, 'query_type': p.query_type, 'tables': p.tables,
                        'pred_columns': pred if p.query_type == 'join' else out, 'scorable': True, 'in_m1': True})
        questions.append({'uid': qid, 'type': typ, 'question': sel[qid]['question'], 'meanings': meanings,
                          'sql': sql})
    work = e9 / 'm1-root/work'
    work.mkdir(parents=True, exist_ok=True)
    (work / 'queries.json').write_text(json.dumps(queries, indent=1))
    (work / 'questions.json').write_text(json.dumps(questions, indent=1))
    titles = json.loads((UDA_NBA / 'runs/m1-root/work/titles.json').read_text())
    (work / 'titles.json').write_text(json.dumps(titles))
    with (e9 / 'gold_report.txt').open('w') as f:
        for k in sorted(report):
            f.write(f'{k[0]:7s} {k[1]:26s} {k[2]:20s} {report[k]}\n')
    print((e9 / 'gold_report.txt').read_text())


if __name__ == '__main__':
    main()
