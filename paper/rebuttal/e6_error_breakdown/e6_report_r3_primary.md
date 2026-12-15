## WUKONG

### all_test_cases

| Ontology | P | R | F1 | Conf. | Subj. hall. | Rel. hall. | Obj. hall. |
|---|---|---|---|---|---|---|---|
| 1_movie | 0.37 | 0.29 | 0.31 | 1.00 | 0.00 | 0.00 | 0.02 |
| 2_music | 0.42 | 0.31 | 0.33 | 1.00 | 0.00 | 0.00 | 0.02 |
| 3_sport | 0.14 | 0.14 | 0.13 | 0.92 | 0.00 | 0.08 | 0.00 |
| 4_book | 0.29 | 0.23 | 0.24 | 1.00 | 0.01 | 0.00 | 0.01 |
| 5_military | 0.11 | 0.14 | 0.12 | 0.81 | 0.00 | 0.19 | 0.00 |
| 6_computer | 0.10 | 0.09 | 0.09 | 1.00 | 0.00 | 0.00 | 0.00 |
| 7_space | 0.64 | 0.65 | 0.64 | 1.00 | 0.00 | 0.00 | 0.02 |
| 8_politics | 0.15 | 0.18 | 0.16 | 1.00 | 0.00 | 0.00 | 0.03 |
| 9_nature | 0.24 | 0.24 | 0.24 | 0.98 | 0.00 | 0.02 | 0.00 |
| 10_culture | 0.34 | 0.37 | 0.35 | 1.00 | 0.00 | 0.00 | 0.00 |
| **global** | 0.28 | 0.27 | 0.26 | 0.97 | 0.00 | 0.03 | 0.01 |

### selected_test_cases

| Ontology | P | R | F1 | Conf. | Subj. hall. | Rel. hall. | Obj. hall. |
|---|---|---|---|---|---|---|---|
| 1_movie | 0.47 | 0.40 | 0.41 | 1.00 | 0.00 | 0.00 | 0.03 |
| 2_music | 0.49 | 0.35 | 0.38 | 1.00 | 0.00 | 0.00 | 0.05 |
| 3_sport | 0.19 | 0.19 | 0.18 | 0.90 | 0.00 | 0.10 | 0.01 |
| 4_book | 0.33 | 0.26 | 0.27 | 1.00 | 0.00 | 0.00 | 0.00 |
| 5_military | 0.12 | 0.14 | 0.12 | 0.72 | 0.00 | 0.28 | 0.01 |
| 6_computer | 0.18 | 0.17 | 0.17 | 1.00 | 0.00 | 0.00 | 0.02 |
| 7_space | 0.77 | 0.79 | 0.77 | 1.00 | 0.01 | 0.00 | 0.02 |
| 8_politics | 0.15 | 0.22 | 0.16 | 1.00 | 0.00 | 0.00 | 0.02 |
| 9_nature | 0.33 | 0.33 | 0.33 | 0.95 | 0.00 | 0.05 | 0.00 |
| 10_culture | 0.45 | 0.49 | 0.46 | 1.00 | 0.00 | 0.00 | 0.00 |
| **global** | 0.28 | 0.27 | 0.26 | 0.97 | 0.00 | 0.03 | 0.01 |

## Comparison (global, all test cases)

| System | P | R | F1 | Conf. | Subj. hall. | Rel. hall. | Obj. hall. |
|---|---|---|---|---|---|---|---|
| WUKONG | 0.28 | 0.27 | 0.26 | 0.97 | 0.00 | 0.03 | 0.01 |

## Gold-triple recall by how the object is modelled

| Object modelled as | Gold triples | Matched | Recall |
|---|---|---|---|
| A typed entity | 5406 | 1721 | 0.318 |
| Generic `Value` node, or entity property with `--literal-properties` | 1730 | 204 | 0.118 |
| Relation absent from the ontology | 96 | 0 | 0.000 |

### Worst value-typed relations

| Ontology | Relation | Gold | Matched | Recall |
|---|---|---|---|---|
| 3_sport | competition_class | 62 | 0 | 0.000 |
| 3_sport | sports_season_of_league_or_competition | 55 | 0 | 0.000 |
| 4_book | followed_by | 50 | 0 | 0.000 |
| 4_book | depicts | 20 | 0 | 0.000 |

## Why recoverable gold triples were missed

Gold triples with both arguments present in the sentence: **4482**, of which **1872** matched (41.8%).

| Cause | Triples | Share of misses |
|---|---|---|
| one entity missing | 951 | 36.4% |
| blocked by endpoint types | 798 | 30.6% |
| both entities found, no link | 411 | 15.7% |
| neither entity found | 252 | 9.7% |
| different relation | 198 | 7.6% |

### Relations most affected by endpoint type gating

| Relation | Blocked |
|---|---|
| 2_music:performer | 109 |
| 6_computer:platform | 96 |
| 3_sport:sport | 66 |
| 3_sport:member_of_sports_team | 48 |
| 3_sport:league | 43 |
| 2_music:producer | 36 |
| 4_book:illustrator | 36 |
| 5_military:military_branch | 31 |

## Coverage and cost

| Ontology | Sentences | With triples | Triples | Docs | Jobs | Failed | Input tok | Output tok | Reasoning tok | Seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| 1_movie | 840 | 493 | 1554 | 794 | 1305 | 0 | 406,143 | 93,238 | 124,482 | 299 |
| 2_music | 675 | 472 | 1076 | 630 | 1120 | 0 | 348,233 | 68,375 | 113,854 | 241 |
| 3_sport | 487 | 302 | 569 | 477 | 814 | 0 | 200,799 | 50,855 | 108,916 | 194 |
| 4_book | 550 | 294 | 616 | 540 | 878 | 0 | 245,606 | 53,070 | 106,805 | 199 |
| 5_military | 230 | 180 | 299 | 222 | 422 | 0 | 105,546 | 23,737 | 40,045 | 88 |
| 6_computer | 230 | 60 | 101 | 220 | 297 | 0 | 246,665 | 15,889 | 38,341 | 67 |
| 7_space | 203 | 168 | 240 | 199 | 365 | 0 | 81,830 | 20,482 | 23,301 | 68 |
| 8_politics | 214 | 185 | 317 | 203 | 396 | 0 | 314,114 | 21,828 | 31,930 | 81 |
| 9_nature | 474 | 283 | 419 | 467 | 864 | 0 | 218,789 | 40,829 | 83,400 | 165 |
| 10_culture | 159 | 84 | 115 | 159 | 275 | 0 | 58,237 | 12,327 | 23,919 | 55 |
| **Total** | 4062 | 2521 | 5306 | 3911 | 6736 | 0 | 2,225,962 | 400,630 | 694,993 | 1457 |
