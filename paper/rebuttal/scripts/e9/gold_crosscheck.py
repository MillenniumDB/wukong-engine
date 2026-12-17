"""E9 gold check without a human pass: (a) every field the E9 gold shares with UDA-Bench's own gold tables (made by
the benchmark's annotators) is compared row by row, matched by article ID; (b) internal consistency across tables.
Disagreements are listed for inspection. For player teams the benchmark gives one team (current or last
club), so the check is whether that team is in the E9 list; clubs outside the NBA cannot be.

    python3 gold_crosscheck.py > ../../e9_heldout/gold/crosscheck.txt
"""
import csv, re
from pathlib import Path

HERE = Path(__file__).resolve()
E9 = HERE.parents[2] / 'e9_heldout/gold'
UDA = HERE.parents[3] / 'uda-nba/data/bench-u/Query/Player'
load = lambda d, t: {r['ID']: r for r in csv.DictReader((d / f'{t}.csv').open())}
n = lambda s: re.sub(r'[^a-z0-9]', '', str(s).lower())
num = lambda s: (re.sub(r'[^0-9.]', '', str(s)) or None)

# (E9 table, E9 column, UDA column, comparison)
PAIRS = [
    ('city', 'state_or_province', 'state_name', 'str'), ('city', 'population', 'population', 'num'),
    ('manager', 'nba_team', 'nba_team', 'str'), ('manager', 'acquisition_year', 'own_year', 'num'),
    ('player', 'draft_year', 'draft_year', 'num'), ('player', 'draft_position', 'draft_pick', 'num'),
    ('player', 'nba_teams', 'team', 'member'), ('team', 'founded_year', 'founded_year', 'num'),
    ('team', 'nba_championships', 'championship', 'num'), ('team', 'home_city', 'location', 'contains'),
]


def same(a, b, how):
    if how == 'num':
        return num(a) is not None and num(b) is not None and float(num(a)) == float(num(b))
    if how == 'str':
        return n(a) == n(b)
    if how == 'contains':
        return n(a) in n(b) or n(b) in n(a)
    # the benchmark's player.team is one team (the current or last club, often outside the NBA): is it in the list?
    return n(b) in {n(x) for x in a.split('||') if x}


tot_ok = tot = 0
print('(a) fields shared with the benchmark gold (both non-empty)')
for t, c9, cu, how in PAIRS:
    e, u = load(E9, t), load(UDA, t)
    rows = [(i, e[i][c9], u[i][cu]) for i in e if i in u and e[i][c9] and u[i][cu]]
    bad = [r for r in rows if not same(r[1], r[2], how)]
    tot += len(rows); tot_ok += len(rows) - len(bad)
    print(f'  {t}.{c9} vs {cu}: {len(rows) - len(bad)}/{len(rows)} agree')
    for i, a, b in bad:
        print(f'      ID {i} {list(e[i].values())[1]}: E9 {a!r} | benchmark {b!r}')
print(f'  total {tot_ok}/{tot} agree')

print('\n(b) internal consistency')
team, city, man, pl = (load(E9, t) for t in ('team', 'city', 'manager', 'player'))
cteams = {n(x) for r in city.values() for x in r['nba_teams'].split('||') if x}
miss = [r['team_name'] for r in team.values() if n(r['team_name']) not in cteams]
print(f'  teams listed under some city: {len(team) - len(miss)}/{len(team)}' + (f'; missing {miss}' if miss else ''))
names = {n(r['team_name']) for r in team.values()}
odd = [(r['city_name'], x) for r in city.values() for x in r['nba_teams'].split('||') if x and n(x) not in names]
print(f'  city team names that are not a team in the corpus: {odd or "none"}')
dup = {}
for r in man.values():
    if r['wnba_team']:
        dup.setdefault(n(r['wnba_team']), []).append(r['name'])
print(f'  WNBA teams claimed by two owners: {[(k, v) for k, v in dup.items() if len(v) > 1] or "none"}')
nt = {}
for r in man.values():
    nt.setdefault(n(r['nba_team']), []).append(r['name'])
print(f'  NBA teams claimed by two owners: {[(k, v) for k, v in nt.items() if len(v) > 1 and k] or "none"}')
cnt = [r['name'] for r in pl.values() if r['nba_team_count'] and r['nba_teams'] and int(r['nba_team_count']) != len(r['nba_teams'].split('||'))]
print(f'  players whose team count differs from their team list: {cnt or "none"}')
ch = [r['team_name'] for r in team.values() if r['nba_championships'] and r['championship_years'] and int(r['nba_championships']) != len(r['championship_years'].split('||'))]
print(f'  teams whose championship count differs from their list of years: {ch or "none"}')
