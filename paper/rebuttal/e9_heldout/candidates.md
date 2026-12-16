# E9 candidate questions (LLM-written from the articles alone; not yet approved)

Model gpt-5.6-luna, reasoning medium; 7891 input / 3077 output tokens.
Sample articles shown to the model: player/60, player/69, team/10, team/17, city/24, owner/9

### q01 (Select)
- Which attributes are stated for every NBA team? For each team, give its full name, home city, conference, division, founding year, home arena, and number of NBA championships.
- Columns: team_name; home_city; conference; division; founding_year; home_arena; championships
- Facts needed: team: name, home_city, conference, division, founded_year, home_arena, NBA_championships

### q02 (Select)
- Which population and geographic attributes are stated for every city that hosts an NBA team? For each city, give its name, state or province, 2020 population, metropolitan area, and NBA team.
- Columns: city; state_or_province; population_2020; metropolitan_area; NBA_team
- Facts needed: city: name, state_or_province, population_2020, metropolitan_area, NBA_team

### q03 (Select)
- Which ownership attributes are stated for every NBA team owner? For each owner, give the owner's full name, NBA team, occupation or business background, birthplace, and stated net worth.
- Columns: owner_name; NBA_team; occupation_or_business_background; birthplace; net_worth
- Facts needed: owner: name, NBA_team, occupation, business_background, birthplace, net_worth

### q04 (Select)
- Which franchise-history attributes are stated for every NBA team? For each team, give its former names, former locations, relocation years, and championship years.
- Columns: team_name; former_names; former_locations; relocation_years; championship_years
- Facts needed: team: name, former_names, former_locations, relocation_years, championship_years

### q05 (Select)
- Which civic attributes are stated for every city that hosts an NBA team? For each city, give its founding year, county or equivalent, major river or body of water, largest employer, and NBA team.
- Columns: city; founding_year; county_or_equivalent; river_or_body_of_water; largest_employer; NBA_team
- Facts needed: city: name, founded_year, county_or_equivalent, river_or_body_of_water, largest_employer, NBA_team

### q06 (Select)
- Which personal and business attributes are stated for every NBA team owner? For each owner, give the owner's full name, education, principal business, NBA team, and other professional sports teams owned.
- Columns: owner_name; education; principal_business; NBA_team; other_sports_teams_owned
- Facts needed: owner: name, education, principal_business, NBA_team, other_sports_teams_owned

### q07 (Filter)
- Which players were selected in the first round of the NBA draft? For each, give the player's full name, draft year, draft position, and selecting team.
- Columns: player_name; draft_year; draft_position; drafting_team
- Facts needed: player: name, NBA_draft_year, draft_round, draft_position, drafting_team

### q08 (Filter)
- Which NBA teams have won at least three championships? For each, give the team name, championship total, and championship years.
- Columns: team_name; championships; championship_years
- Facts needed: team: name, NBA_championships, championship_years

### q09 (Filter)
- Which host cities had a population of at least 500,000 in the census year stated in the article? For each, give the city, census year, and population.
- Columns: city; census_year; population
- Facts needed: city: name, census_year, population

### q10 (Filter)
- Which owners are described as billionaires or as having a net worth of at least one billion U.S. dollars? For each, give the owner's full name, NBA team, and stated net worth.
- Columns: owner_name; NBA_team; net_worth
- Facts needed: owner: name, NBA_team, net_worth, billionaire_status

### q11 (Filter)
- Which players played for at least three NBA teams? For each, give the player's full name, number of NBA teams, and the teams named in the article.
- Columns: player_name; NBA_team_count; NBA_teams
- Facts needed: player: name, NBA_teams, NBA_team_count

### q12 (Filter)
- Which NBA teams have won a championship in the 2020s? For each, give the team name and the championship year or years.
- Columns: team_name; championship_years
- Facts needed: team: name, championship_years

### q13 (Agg)
- How many NBA teams are in each conference? For each conference, give the conference name and team count.
- Columns: conference; team_count
- Facts needed: team: conference

### q14 (Agg)
- Which host city has the largest population in the census figures stated in the articles? Give the city, census year, and population.
- Columns: city; census_year; population
- Facts needed: city: name, census_year, population

### q15 (Agg)
- What is the average founding year of NBA teams in each conference? For each conference, give the conference name and average founding year.
- Columns: conference; average_founding_year
- Facts needed: team: conference, founded_year

### q16 (Agg)
- How many NBA championships were won by teams in each conference, based on the championship totals stated in the team articles? For each conference, give the conference name and summed championships.
- Columns: conference; summed_championships
- Facts needed: team: conference, NBA_championships

### q17 (Agg)
- Which player has the highest stated career NBA scoring total? Give the player's full name and career points.
- Columns: player_name; career_NBA_points
- Facts needed: player: name, career_NBA_points

### q18 (Agg)
- How many owners are described as owning a WNBA team in addition to an NBA team? Give the count and the owners identified.
- Columns: owner_count; owners
- Facts needed: owner: name, NBA_team, WNBA_team

### q19 (Join)
- Which NBA teams play in each host city? For each team-city pair, give the team name, city, state or province, and home arena.
- Columns: team_name; city; state_or_province; home_arena
- Facts needed: team: name, home_city, home_arena; city: name, state_or_province, NBA_team

### q20 (Join)
- Which owners are associated with which NBA teams? For each team-owner pair, give the team name, owner name, ownership start year if stated, and the owner's principal business.
- Columns: team_name; owner_name; ownership_start_year; principal_business
- Facts needed: team: name, owner; owner: name, NBA_team, ownership_start_year, principal_business

### q21 (Join)
- Which players played for the Milwaukee Bucks? For each player named in the player articles, give the player's full name, Bucks tenure, and position.
- Columns: player_name; Bucks_tenure; position
- Facts needed: player: name, team_history, Milwaukee_Bucks_tenure, position

### q22 (Join)
- Which players were coached by Steve Kerr on the Golden State Warriors? For each player explicitly linked to Kerr's Warriors tenure, give the player's full name and the relevant Warriors season or seasons.
- Columns: player_name; Warriors_season_or_seasons
- Facts needed: player: name, Golden_State_Warriors_seasons; team: name, head_coach, coaching_tenure

### q23 (Join)
- Which NBA teams are associated with owners who also own professional sports teams outside the NBA? For each team-owner pair, give the NBA team, owner, and other professional team or teams.
- Columns: NBA_team; owner_name; other_professional_teams
- Facts needed: team: name, owner; owner: name, NBA_team, other_professional_teams

### q24 (Join)
- Which host cities are home to teams that have won the NBA championship? For each city-team pair, give the city, state or province, team name, and championship years.
- Columns: city; state_or_province; team_name; championship_years
- Facts needed: city: name, state_or_province, NBA_team; team: name, NBA_championships, championship_years

### q25 (Mixed)
- Which teams with at least two NBA championships are located in cities with populations above 500,000 in the census figures stated in the articles? For each, give the team, city, championship total, and city population.
- Columns: team_name; city; championships; city_population
- Facts needed: team: name, home_city, NBA_championships; city: name, NBA_team, population, census_year

### q26 (Mixed)
- Which players selected in the first round later played for the Golden State Warriors? For each, give the player's full name, draft year, draft position, and Warriors tenure.
- Columns: player_name; draft_year; draft_position; Warriors_tenure
- Facts needed: player: name, draft_round, draft_year, draft_position, team_history, Golden_State_Warriors_tenure; team: name

### q27 (Mixed)
- Which NBA teams have won a championship since 2015 and are owned by owners described as billionaires? For each, give the team name, championship years since 2015, owner name, and stated net worth.
- Columns: team_name; recent_championship_years; owner_name; net_worth
- Facts needed: team: name, championship_years, owner; owner: name, NBA_team, net_worth, billionaire_status

### q28 (Mixed)
- Among cities with populations above one million in the census figures stated in the articles, which host the NBA teams with the most championships? For each, give the city, population, team name, and championship total.
- Columns: city; population; team_name; championships
- Facts needed: city: name, population, census_year, NBA_team; team: name, NBA_championships

### q29 (Mixed)
- Which players with at least 10 stated NBA seasons played for a team that won a championship during their tenure? For each, give the player's full name, NBA seasons, team, and overlapping championship year or years.
- Columns: player_name; NBA_seasons; team_name; overlapping_championship_years
- Facts needed: player: name, NBA_seasons, team_history, team_tenures; team: name, championship_years

### q30 (Mixed)
- Which owners acquired their NBA teams before 2000 and are described as real estate developers or investment executives? For each, give the owner's full name, NBA team, acquisition year, and business description.
- Columns: owner_name; NBA_team; acquisition_year; business_description
- Facts needed: owner: name, NBA_team, acquisition_year, occupation, business_background
