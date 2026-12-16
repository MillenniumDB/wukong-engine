"""E9 candidates: questions written by an LLM from the NBA articles alone (titles plus a few full articles), without
the gold tables, the benchmark's questions or the extraction schema. Output: e9/candidates.json and candidates.md
for the authors to review. The gold answers are built and checked in a later step."""
import json, os, random, sys
from pathlib import Path
from openai import OpenAI

DOCS = Path.home() / 'wukong-rebuttal/share/uda-nba-share/data/docs'
OUT = Path.home() / 'wukong-rebuttal/e9'
TYPES = {'player': 'players', 'team': 'NBA teams', 'city': 'cities that host NBA teams', 'owner': 'team owners'}
random.seed(0)
titles, samples = {}, []
for t in TYPES:
    files = sorted((DOCS / t / t).glob('*.txt'))
    titles[t] = [f.stem for f in files]
    for f in random.sample(files, 2 if t in ('player', 'team') else 1):
        samples.append((t, f.stem, f.read_text(errors='replace')[:6000]))

system = ("You write evaluation questions for a question-answering benchmark over a database built from a corpus of "
          "English Wikipedia articles. You see the list of article titles and a few full articles. You do not know how the "
          "database is structured; ask what a basketball analyst would want to know from these articles.")
user = f"""The corpus has {sum(len(v) for v in titles.values())} articles in four groups:
""" + "\n".join(f"- {TYPES[t]} ({len(v)}): " + "; ".join(v) for t, v in titles.items()) + """

Here are a few full articles, truncated, to show what they contain:

""" + "\n\n".join(f"=== {t}: {name} ===\n{txt}" for t, name, txt in samples) + """

Write 30 questions, 6 of each of these five types:
- Select: list a few attributes for every entity of one group (prefer teams, cities or owners, so the answer has at most 30 rows);
- Filter: entities satisfying one or more conditions on their attributes;
- Agg: a count, a maximum, a minimum, an average or a sum, possibly grouped;
- Join: combine two groups (a player and a team, a team and its city, a team and its owner);
- Mixed: a condition plus a join or an aggregation.

Rules:
1. Every question must be answerable from these articles alone, with facts stated explicitly in the text. Do not use
   facts you know from elsewhere. Prefer facts that Wikipedia articles of this kind state routinely (dates, places,
   numbers, names, positions, awards, teams, coaches, arenas, colleges, draft information, founding years, titles,
   populations, business background of owners, ...). Do not restrict yourself to any particular set of attributes.
2. The answer is a set of rows that can be checked line by line against the articles. No opinions, no "why".
   Prefer answers with 1 to 40 rows; never an empty answer and never "all of them".
3. One sentence per question, in English, that says which columns the answer has, in the style:
   "Which players were born outside the United States? For each, give the player's full name and the country of birth."
4. If a question depends on time (age, current team, current owner), say "as described in the article".
5. For each question also give: the output columns as short meanings (one per column), and the facts needed per
   article group, as a list of short attribute names (e.g. player: birth_country; team: head_coach).

Return JSON: {"questions": [{"id": "q01", "type": "Select|Filter|Agg|Join|Mixed", "question": "...",
"columns": ["...", ...], "needed_facts": {"player": ["..."], "team": ["..."], "city": ["..."], "owner": ["..."]}}, ...]}"""

client = OpenAI()
resp = client.chat.completions.create(model='gpt-5.6-luna', reasoning_effort='medium',
                                      messages=[{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
                                      response_format={'type': 'json_object'})
data = json.loads(resp.choices[0].message.content)
OUT.mkdir(exist_ok=True)
(OUT / 'generation_prompt.txt').write_text(system + '\n\n' + user)
(OUT / 'candidates.json').write_text(json.dumps(data, indent=1, ensure_ascii=False))
u = resp.usage
lines = ['# E9 candidate questions (LLM-written from the articles alone; not yet approved)', '',
         f'Model gpt-5.6-luna, reasoning medium; {u.prompt_tokens} input / {u.completion_tokens} output tokens.',
         f'Sample articles shown to the model: ' + ', '.join(f'{t}/{n}' for t, n, _ in samples), '']
for q in data['questions']:
    lines += [f"### {q['id']} ({q['type']})", f"- {q['question']}", f"- Columns: " + '; '.join(q['columns']),
              f"- Facts needed: " + '; '.join(f"{g}: {', '.join(v)}" for g, v in q.get('needed_facts', {}).items() if v), '']
(OUT / 'candidates.md').write_text('\n'.join(lines))
print(len(data['questions']), 'questions;', u.prompt_tokens, 'in', u.completion_tokens, 'out')
