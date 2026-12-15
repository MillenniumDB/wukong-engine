## WUKONG

### all_test_cases

| Ontology | P | R | F1 | Conf. | Subj. hall. | Rel. hall. | Obj. hall. |
|---|---|---|---|---|---|---|---|
| 1_movie | 0.38 | 0.29 | 0.31 | 1.00 | 0.00 | 0.00 | 0.02 |
| 2_music | 0.41 | 0.30 | 0.32 | 1.00 | 0.00 | 0.00 | 0.02 |
| 3_sport | 0.12 | 0.12 | 0.11 | 0.92 | 0.00 | 0.08 | 0.00 |
| 4_book | 0.30 | 0.24 | 0.25 | 1.00 | 0.00 | 0.00 | 0.01 |
| 5_military | 0.12 | 0.15 | 0.13 | 0.81 | 0.00 | 0.19 | 0.00 |
| 6_computer | 0.09 | 0.09 | 0.08 | 1.00 | 0.00 | 0.00 | 0.00 |
| 7_space | 0.63 | 0.63 | 0.63 | 1.00 | 0.00 | 0.00 | 0.01 |
| 8_politics | 0.16 | 0.18 | 0.17 | 1.00 | 0.00 | 0.00 | 0.03 |
| 9_nature | 0.26 | 0.27 | 0.26 | 0.98 | 0.00 | 0.02 | 0.00 |
| 10_culture | 0.29 | 0.33 | 0.30 | 1.00 | 0.00 | 0.00 | 0.00 |
| **global** | 0.28 | 0.26 | 0.26 | 0.97 | 0.00 | 0.03 | 0.01 |

### selected_test_cases

| Ontology | P | R | F1 | Conf. | Subj. hall. | Rel. hall. | Obj. hall. |
|---|---|---|---|---|---|---|---|
| 1_movie | 0.47 | 0.39 | 0.41 | 1.00 | 0.00 | 0.00 | 0.02 |
| 2_music | 0.54 | 0.38 | 0.42 | 1.00 | 0.00 | 0.00 | 0.04 |
| 3_sport | 0.17 | 0.17 | 0.16 | 0.91 | 0.00 | 0.09 | 0.01 |
| 4_book | 0.36 | 0.29 | 0.31 | 1.00 | 0.00 | 0.00 | 0.00 |
| 5_military | 0.12 | 0.14 | 0.12 | 0.72 | 0.00 | 0.28 | 0.01 |
| 6_computer | 0.16 | 0.18 | 0.16 | 1.00 | 0.00 | 0.00 | 0.00 |
| 7_space | 0.74 | 0.76 | 0.74 | 1.00 | 0.00 | 0.00 | 0.01 |
| 8_politics | 0.20 | 0.23 | 0.21 | 1.00 | 0.00 | 0.00 | 0.02 |
| 9_nature | 0.36 | 0.37 | 0.36 | 0.95 | 0.00 | 0.05 | 0.00 |
| 10_culture | 0.32 | 0.37 | 0.33 | 1.00 | 0.00 | 0.00 | 0.00 |
| **global** | 0.28 | 0.26 | 0.26 | 0.97 | 0.00 | 0.03 | 0.01 |

## Comparison (global, all test cases)

| System | P | R | F1 | Conf. | Subj. hall. | Rel. hall. | Obj. hall. |
|---|---|---|---|---|---|---|---|
| WUKONG | 0.28 | 0.26 | 0.26 | 0.97 | 0.00 | 0.03 | 0.01 |

## Gold-triple recall by how the object is modelled

| Object modelled as | Gold triples | Matched | Recall |
|---|---|---|---|
| A typed entity | 5406 | 1723 | 0.319 |
| Generic `Value` node, or entity property with `--literal-properties` | 1730 | 182 | 0.105 |
| Relation absent from the ontology | 96 | 0 | 0.000 |

### Worst value-typed relations

| Ontology | Relation | Gold | Matched | Recall |
|---|---|---|---|---|
| 3_sport | competition_class | 62 | 0 | 0.000 |
| 3_sport | sports_season_of_league_or_competition | 55 | 0 | 0.000 |
| 4_book | followed_by | 50 | 0 | 0.000 |
| 4_book | depicts | 20 | 0 | 0.000 |

## Why recoverable gold triples were missed

Gold triples with both arguments present in the sentence: **4482**, of which **1860** matched (41.5%).

| Cause | Triples | Share of misses |
|---|---|---|
| one entity missing | 930 | 35.5% |
| blocked by endpoint types | 808 | 30.8% |
| both entities found, no link | 418 | 15.9% |
| neither entity found | 260 | 9.9% |
| different relation | 206 | 7.9% |

### Relations most affected by endpoint type gating

| Relation | Blocked |
|---|---|
| 2_music:performer | 102 |
| 6_computer:platform | 102 |
| 3_sport:sport | 67 |
| 3_sport:member_of_sports_team | 51 |
| 3_sport:league | 49 |
| 2_music:producer | 43 |
| 5_military:military_branch | 36 |
| 4_book:illustrator | 33 |

## Coverage and cost

| Ontology | Sentences | With triples | Triples | Docs | Jobs | Failed | Input tok | Output tok | Reasoning tok | Seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| 1_movie | 840 | 491 | 1505 | 794 | 1303 | 0 | 406,289 | 91,877 | 124,423 | 299 |
| 2_music | 675 | 457 | 1014 | 630 | 1124 | 0 | 342,592 | 67,685 | 112,763 | 256 |
| 3_sport | 487 | 284 | 507 | 477 | 788 | 0 | 184,498 | 49,057 | 105,867 | 198 |
| 4_book | 550 | 301 | 645 | 540 | 880 | 0 | 252,820 | 53,354 | 108,462 | 212 |
| 5_military | 230 | 181 | 296 | 222 | 415 | 0 | 102,710 | 23,449 | 39,851 | 96 |
| 6_computer | 230 | 65 | 101 | 220 | 300 | 0 | 247,881 | 15,835 | 38,623 | 77 |
| 7_space | 203 | 165 | 231 | 199 | 364 | 0 | 81,177 | 19,993 | 22,724 | 69 |
| 8_politics | 214 | 183 | 296 | 203 | 393 | 0 | 313,386 | 21,418 | 32,891 | 86 |
| 9_nature | 474 | 292 | 443 | 467 | 864 | 0 | 219,880 | 41,540 | 82,862 | 173 |
| 10_culture | 159 | 80 | 108 | 159 | 273 | 0 | 57,593 | 11,858 | 24,441 | 63 |
| **Total** | 4062 | 2499 | 5146 | 3911 | 6704 | 0 | 2,208,826 | 396,066 | 692,907 | 1529 |
