"""E9 gold, step 1: extract from every article the facts the 25 held-out questions need (e9_heldout/selected.json),
each with a verbatim quote; a fact is kept only if its quote occurs in the article (whitespace and quotes normalized).

One call per article (gpt-5.6-luna, reasoning low, strict JSON schema), with the facts of the article's type only.
The extractor sees the article and the fact definitions below; never the questions, the benchmark's gold tables or
any graph. Raw responses and checked facts go to <out>/raw/<type>_<id>.json.

    cd paper/uda-nba && envs/m1-harness/bin/python ../rebuttal/scripts/e9/gold_extract.py runs/e9
"""

import json
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from openai import OpenAI

DOCS = Path('data/docs')
MODEL, EFFORT = 'gpt-5.6-luna', 'low'

# fact -> (JSON type, definition). Lists are JSON arrays of strings. Every fact is about the article's subject.
FACTS = {
    'team': {
        'home_arena': ('string', 'the name of the arena where the team currently plays its home games'),
        'conference': ('string', "the NBA conference the team currently plays in: 'Eastern' or 'Western'"),
        'home_city': ('string', 'the city where the team is currently based, as the article names it (e.g. "Boston")'),
        'founded_year': ('integer', 'the year the franchise was founded'),
        'nba_championships': ('integer', 'the number of NBA championships the franchise has won'),
        'championship_years': ('list', 'the years of the NBA championships the franchise won, as the year the Finals '
                                       'were played (e.g. 2016 for the 2015–16 season), four digits each'),
        'owners': ('list', 'the full names of the current principal or controlling owners of the team'),
    },
    'city': {
        'state_or_province': ('string', 'the full name of the U.S. state or Canadian province the city is in'),
        'population': ('integer', 'the city population as of the most recent census the article states'),
        'census_year': ('integer', 'the year of that census'),
        'nba_teams': ('list', 'the NBA teams based in the city, full names'),
    },
    'owner': {
        'nba_team': ('string', 'the NBA team the person owns or controls, full name'),
        'principal_business': ('string', 'the person\'s principal business, in a few words (e.g. "real estate '
                                         'development", "software")'),
        'net_worth_billion_usd': ('number', 'the net worth the article states, in billions of U.S. dollars'),
        'billionaire': ('string', "'yes' if the article calls the person a billionaire or states a net worth of at "
                                  "least one billion U.S. dollars, else 'no'"),
        'wnba_team': ('string', 'the WNBA team the person also owns, full name, if any'),
        'other_professional_teams': ('list', 'professional sports teams outside the NBA the person owns or co-owns '
                                             '(WNBA, NFL, NHL, MLB, MLS, European clubs...), full names'),
        'acquisition_year': ('integer', 'the year the person acquired the NBA team or the controlling stake'),
        'real_estate_or_investment': ('string', "'yes' if the article describes the person as a real estate "
                                                "developer or as an investment or finance executive, else 'no'"),
    },
    'player': {
        'nba_teams': ('list', 'every NBA team the player has played for, full franchise names as the article gives '
                              'them'),
        'nba_team_count': ('integer', 'the number of different NBA teams the player has played for'),
        'draft_round': ('integer', 'the round of the NBA draft in which the player was selected'),
        'draft_year': ('integer', 'the year of the NBA draft in which the player was selected'),
        'draft_position': ('integer', 'the overall pick number with which the player was selected'),
        'drafting_team': ('string', 'the NBA team that selected the player in the draft, full name'),
        'career_points': ('integer', 'the player\'s career total of NBA points (regular season), as stated'),
        'position': ('string', 'the player\'s position as the article states it (e.g. "point guard")'),
        'bucks_tenure': ('string', 'the years the player played for the Milwaukee Bucks, as first–last year '
                                   '(e.g. "2014–2019"); several spells separated by ", "'),
        'warriors_tenure': ('string', 'the years the player played for the Golden State Warriors, same format'),
    },
}


def schema(t: str) -> dict:
    props = {}
    for f, (ty, _) in FACTS[t].items():
        val = {'type': ['array', 'null'], 'items': {'type': 'string'}} if ty == 'list' else {'type': [ty, 'null']}
        props[f] = {'type': 'object', 'additionalProperties': False, 'required': ['value', 'quote'],
                    'properties': {'value': val, 'quote': {'type': ['string', 'null']}}}
    return {'name': f'{t}_facts', 'strict': True,
            'schema': {'type': 'object', 'additionalProperties': False, 'required': list(props), 'properties': props}}


def prompt(t: str, text: str) -> list[dict]:
    defs = '\n'.join(f'- {f} ({ty}): {d}' for f, (ty, d) in FACTS[t].items())
    return [
        {'role': 'system', 'content': (
            'You read one encyclopedia article and report facts about its subject. For each fact give the value and '
            'a quote: one passage copied character for character from the article that states it (for a count or a '
            'yes/no, the passage it rests on). If the article does not state a fact, give value null and quote null. '
            'Do not use outside knowledge.')},
        {'role': 'user', 'content': f'Facts about the article\'s subject ({t}):\n{defs}\n\nArticle:\n{text}'},
    ]


def norm(s: str) -> str:
    s = unicodedata.normalize('NFKC', s).replace('’', "'").replace('‘', "'").replace('“', '"')
    s = s.replace('”', '"').replace('–', '-').replace('—', '-')
    return ' '.join(s.split()).lower()


def quote_ok(quote: str | None, text: str) -> bool:
    if not quote:
        return False
    q, a = norm(quote), norm(text)
    if q in a:
        return True
    # an elided quote ("... ") counts if each of its parts of 4+ words occurs
    parts = [p.strip() for p in re.split(r'\.\.\.|…', q) if len(p.split()) >= 4]
    return bool(parts) and all(p in a for p in parts)


def run(client: OpenAI, t: str, path: Path, out: Path) -> str:
    dest = out / 'raw' / f'{t}_{path.stem}.json'
    if dest.exists():
        return f'{dest.name} cached'
    text = path.read_text()
    r = client.chat.completions.create(model=MODEL, reasoning_effort=EFFORT, messages=prompt(t, text),
                                       response_format={'type': 'json_schema', 'json_schema': schema(t)})
    facts = json.loads(r.choices[0].message.content)
    checked = {f: {**v, 'quote_found': quote_ok(v['quote'], text)} for f, v in facts.items()}
    u = r.usage
    dest.write_text(json.dumps({'type': t, 'id': int(path.stem), 'facts': checked,
                                'usage': {'input': u.prompt_tokens, 'output': u.completion_tokens}}, indent=1,
                               ensure_ascii=False))
    return dest.name


def main() -> None:
    out = Path(sys.argv[1])
    (out / 'raw').mkdir(parents=True, exist_ok=True)
    client = OpenAI()
    jobs = [(t, p) for t in FACTS for p in sorted((DOCS / t / t).glob('*.txt'), key=lambda p: int(p.stem))]
    if len(sys.argv) > 2:  # pilot: first n articles of each type
        n = int(sys.argv[2])
        jobs = [j for t in FACTS for j in [x for x in jobs if x[0] == t][:n]]
    with ThreadPoolExecutor(12) as ex:
        for name in ex.map(lambda j: run(client, j[0], j[1], out), jobs):
            print(name, flush=True)


if __name__ == '__main__':
    main()
