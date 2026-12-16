# E9: selected held-out questions (proposed selection, 2026-12-16)

From `candidates.md` (30 LLM-written questions). Dropped: q04, q05, q06 (attributes few articles state: former names,
rivers, largest employer, education), q22 (players coached by Kerr: needs cross-article inference by season) and q29
(championships during a tenure: too inferential to check by hand). The three Select questions were trimmed to two or
three attributes that every article of the group states. 25 questions remain; 20 are enough. Juan may adjust.

## Protocol (for Juan)

1. Fix the set (drop or edit here, then freeze: no change after seeing results).
2. Gold: for each question, the facts needed (field `needed_facts`) are extracted from every relevant article by an LLM
   that returns, per fact, the value and a verbatim quote; keep a row only if the quote occurs in the article text
   (automatic check); then hand-check a sample. Build one gold table per question (entity names map to document ids),
   and a `queries.json` entry per question in the M1 format (uid, type, question, meanings, sql over the gold table).
3. Run the unchanged QA protocol (`m1/sys_wukong.py`, `sys_typed.py`, `sys_floor.py`; LightRAG/GraphRAG optional)
   on the existing graphs: Wukong s4 (three builds), OntoGPT, Neo4j, LlamaIndex (and their guided versions if wanted).
4. Report macro F1 per system, paired Wukong minus each (`m1/paired.py`), and for each question whether it is
   expressible in the submitted schema (which of the needed facts are schema fields).
5. In the rebuttal: say the questions were written by an LLM from the articles alone, without the gold tables, the
   benchmark questions or the schema, and that the answers were checked against the articles.

## Questions

### h01 (Select; from q01)
- What are the home arena and conference of every NBA team? For each team, give its full name, home arena and conference.
- Columns: team name; home arena; conference
- Facts needed: team: name, home_city, conference, division, founded_year, home_arena, NBA_championships
- Note: trimmed to attributes every team article states

### h02 (Select; from q02)
- In which state or province is every city that hosts an NBA team, and which team plays there? For each city, give the city, the state or province and the NBA team.
- Columns: city; state or province; NBA team
- Facts needed: city: name, state_or_province, population_2020, metropolitan_area, NBA_team
- Note: trimmed

### h03 (Select; from q03)
- What is the principal business of every NBA team owner? For each owner, give the owner's full name, the NBA team and the principal business as described in the article.
- Columns: owner name; NBA team; principal business
- Facts needed: owner: name, NBA_team, occupation, business_background, birthplace, net_worth
- Note: trimmed; drop net worth and birthplace

### h04 (Filter; from q07)
- Which players were selected in the first round of the NBA draft? For each, give the player's full name, draft year, draft position, and selecting team.
- Columns: player_name; draft_year; draft_position; drafting_team
- Facts needed: player: name, NBA_draft_year, draft_round, draft_position, drafting_team

### h05 (Filter; from q08)
- Which NBA teams have won at least three championships? For each, give the team name, championship total, and championship years.
- Columns: team_name; championships; championship_years
- Facts needed: team: name, NBA_championships, championship_years

### h06 (Filter; from q09)
- Which host cities had a population of at least 500,000 in the census year stated in the article? For each, give the city, census year, and population.
- Columns: city; census_year; population
- Facts needed: city: name, census_year, population

### h07 (Filter; from q10)
- Which owners are described as billionaires or as having a net worth of at least one billion U.S. dollars? For each, give the owner's full name, NBA team, and stated net worth.
- Columns: owner_name; NBA_team; net_worth
- Facts needed: owner: name, NBA_team, net_worth, billionaire_status

### h08 (Filter; from q11)
- Which players played for at least three NBA teams? For each, give the player's full name, number of NBA teams, and the teams named in the article.
- Columns: player_name; NBA_team_count; NBA_teams
- Facts needed: player: name, NBA_teams, NBA_team_count

### h09 (Filter; from q12)
- Which NBA teams have won a championship in the 2020s? For each, give the team name and the championship year or years.
- Columns: team_name; championship_years
- Facts needed: team: name, championship_years

### h10 (Agg; from q13)
- How many NBA teams are in each conference? For each conference, give the conference name and team count.
- Columns: conference; team_count
- Facts needed: team: conference

### h11 (Agg; from q14)
- Which host city has the largest population in the census figures stated in the articles? Give the city, census year, and population.
- Columns: city; census_year; population
- Facts needed: city: name, census_year, population

### h12 (Agg; from q15)
- What is the average founding year of NBA teams in each conference? For each conference, give the conference name and average founding year.
- Columns: conference; average_founding_year
- Facts needed: team: conference, founded_year

### h13 (Agg; from q16)
- How many NBA championships were won by teams in each conference, based on the championship totals stated in the team articles? For each conference, give the conference name and summed championships.
- Columns: conference; summed_championships
- Facts needed: team: conference, NBA_championships

### h14 (Agg; from q17)
- Which player has the highest stated career NBA scoring total? Give the player's full name and career points.
- Columns: player_name; career_NBA_points
- Facts needed: player: name, career_NBA_points

### h15 (Agg; from q18)
- How many owners are described as owning a WNBA team in addition to an NBA team? Give the count and the owners identified.
- Columns: owner_count; owners
- Facts needed: owner: name, NBA_team, WNBA_team

### h16 (Join; from q19)
- Which NBA teams play in each host city? For each team-city pair, give the team name, city, state or province, and home arena.
- Columns: team_name; city; state_or_province; home_arena
- Facts needed: team: name, home_city, home_arena; city: name, state_or_province, NBA_team

### h17 (Join; from q20)
- Which owners are associated with which NBA teams? For each team-owner pair, give the team name, owner name, ownership start year if stated, and the owner's principal business.
- Columns: team_name; owner_name; ownership_start_year; principal_business
- Facts needed: team: name, owner; owner: name, NBA_team, ownership_start_year, principal_business

### h18 (Join; from q21)
- Which players played for the Milwaukee Bucks? For each player named in the player articles, give the player's full name, Bucks tenure, and position.
- Columns: player_name; Bucks_tenure; position
- Facts needed: player: name, team_history, Milwaukee_Bucks_tenure, position

### h19 (Join; from q23)
- Which NBA teams are associated with owners who also own professional sports teams outside the NBA? For each team-owner pair, give the NBA team, owner, and other professional team or teams.
- Columns: NBA_team; owner_name; other_professional_teams
- Facts needed: team: name, owner; owner: name, NBA_team, other_professional_teams

### h20 (Join; from q24)
- Which host cities are home to teams that have won the NBA championship? For each city-team pair, give the city, state or province, team name, and championship years.
- Columns: city; state_or_province; team_name; championship_years
- Facts needed: city: name, state_or_province, NBA_team; team: name, NBA_championships, championship_years

### h21 (Mixed; from q25)
- Which teams with at least two NBA championships are located in cities with populations above 500,000 in the census figures stated in the articles? For each, give the team, city, championship total, and city population.
- Columns: team_name; city; championships; city_population
- Facts needed: team: name, home_city, NBA_championships; city: name, NBA_team, population, census_year

### h22 (Mixed; from q26)
- Which players selected in the first round later played for the Golden State Warriors? For each, give the player's full name, draft year, draft position, and Warriors tenure.
- Columns: player_name; draft_year; draft_position; Warriors_tenure
- Facts needed: player: name, draft_round, draft_year, draft_position, team_history, Golden_State_Warriors_tenure; team: name

### h23 (Mixed; from q27)
- Which NBA teams have won a championship since 2015 and are owned by owners described as billionaires? For each, give the team name, championship years since 2015, owner name, and stated net worth.
- Columns: team_name; recent_championship_years; owner_name; net_worth
- Facts needed: team: name, championship_years, owner; owner: name, NBA_team, net_worth, billionaire_status

### h24 (Mixed; from q28)
- Among cities with populations above one million in the census figures stated in the articles, which host the NBA teams with the most championships? For each, give the city, population, team name, and championship total.
- Columns: city; population; team_name; championships
- Facts needed: city: name, population, census_year, NBA_team; team: name, NBA_championships

### h25 (Mixed; from q30)
- Which owners acquired their NBA teams before 2000 and are described as real estate developers or investment executives? For each, give the owner's full name, NBA team, acquisition year, and business description.
- Columns: owner_name; NBA_team; acquisition_year; business_description
- Facts needed: owner: name, NBA_team, acquisition_year, occupation, business_background
