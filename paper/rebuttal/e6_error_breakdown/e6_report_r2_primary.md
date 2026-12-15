## WUKONG

### all_test_cases

| Ontology | P | R | F1 | Conf. | Subj. hall. | Rel. hall. | Obj. hall. |
|---|---|---|---|---|---|---|---|
| 1_movie | 0.38 | 0.29 | 0.31 | 1.00 | 0.00 | 0.00 | 0.02 |
| 2_music | 0.40 | 0.30 | 0.32 | 1.00 | 0.00 | 0.00 | 0.02 |
| 3_sport | 0.13 | 0.13 | 0.13 | 0.91 | 0.00 | 0.09 | 0.01 |
| 4_book | 0.30 | 0.24 | 0.25 | 1.00 | 0.00 | 0.00 | 0.01 |
| 5_military | 0.14 | 0.18 | 0.15 | 0.80 | 0.00 | 0.20 | 0.00 |
| 6_computer | 0.12 | 0.12 | 0.12 | 1.00 | 0.00 | 0.00 | 0.00 |
| 7_space | 0.66 | 0.67 | 0.66 | 1.00 | 0.00 | 0.00 | 0.02 |
| 8_politics | 0.18 | 0.18 | 0.18 | 1.00 | 0.00 | 0.00 | 0.03 |
| 9_nature | 0.26 | 0.26 | 0.25 | 0.99 | 0.00 | 0.01 | 0.00 |
| 10_culture | 0.32 | 0.36 | 0.33 | 1.00 | 0.00 | 0.00 | 0.00 |
| **global** | 0.29 | 0.27 | 0.27 | 0.97 | 0.00 | 0.03 | 0.01 |

### selected_test_cases

| Ontology | P | R | F1 | Conf. | Subj. hall. | Rel. hall. | Obj. hall. |
|---|---|---|---|---|---|---|---|
| 1_movie | 0.48 | 0.39 | 0.41 | 1.00 | 0.00 | 0.00 | 0.03 |
| 2_music | 0.47 | 0.32 | 0.36 | 1.00 | 0.00 | 0.00 | 0.04 |
| 3_sport | 0.18 | 0.19 | 0.18 | 0.88 | 0.00 | 0.12 | 0.01 |
| 4_book | 0.37 | 0.30 | 0.31 | 1.00 | 0.00 | 0.00 | 0.00 |
| 5_military | 0.12 | 0.14 | 0.13 | 0.72 | 0.00 | 0.28 | 0.01 |
| 6_computer | 0.22 | 0.23 | 0.21 | 1.00 | 0.00 | 0.00 | 0.00 |
| 7_space | 0.77 | 0.79 | 0.77 | 1.00 | 0.01 | 0.00 | 0.02 |
| 8_politics | 0.22 | 0.22 | 0.22 | 1.00 | 0.00 | 0.00 | 0.02 |
| 9_nature | 0.35 | 0.35 | 0.34 | 0.96 | 0.00 | 0.04 | 0.00 |
| 10_culture | 0.43 | 0.47 | 0.44 | 1.00 | 0.00 | 0.00 | 0.00 |
| **global** | 0.29 | 0.27 | 0.27 | 0.97 | 0.00 | 0.03 | 0.01 |

## Comparison (global, all test cases)

| System | P | R | F1 | Conf. | Subj. hall. | Rel. hall. | Obj. hall. |
|---|---|---|---|---|---|---|---|
| WUKONG | 0.29 | 0.27 | 0.27 | 0.97 | 0.00 | 0.03 | 0.01 |

## Gold-triple recall by how the object is modelled

| Object modelled as | Gold triples | Matched | Recall |
|---|---|---|---|
| A typed entity | 5406 | 1746 | 0.323 |
| Generic `Value` node, or entity property with `--literal-properties` | 1730 | 207 | 0.120 |
| Relation absent from the ontology | 96 | 0 | 0.000 |

### Worst value-typed relations

| Ontology | Relation | Gold | Matched | Recall |
|---|---|---|---|---|
| 3_sport | competition_class | 62 | 0 | 0.000 |
| 4_book | followed_by | 50 | 0 | 0.000 |
| 4_book | depicts | 20 | 0 | 0.000 |

## Why recoverable gold triples were missed

Gold triples with both arguments present in the sentence: **4482**, of which **1900** matched (42.4%).

| Cause | Triples | Share of misses |
|---|---|---|
| one entity missing | 934 | 36.2% |
| blocked by endpoint types | 793 | 30.7% |
| both entities found, no link | 402 | 15.6% |
| neither entity found | 248 | 9.6% |
| different relation | 205 | 7.9% |

### Relations most affected by endpoint type gating

| Relation | Blocked |
|---|---|
| 2_music:performer | 103 |
| 6_computer:platform | 96 |
| 3_sport:sport | 70 |
| 3_sport:member_of_sports_team | 49 |
| 3_sport:league | 44 |
| 2_music:producer | 39 |
| 5_military:military_branch | 37 |
| 3_sport:sports_season_of_league_or_competition | 31 |

## Coverage and cost

| Ontology | Sentences | With triples | Triples | Docs | Jobs | Failed | Input tok | Output tok | Reasoning tok | Seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| 1_movie | 840 | 502 | 1576 | 794 | 1310 | 0 | 410,579 | 93,958 | 130,734 | 293 |
| 2_music | 675 | 465 | 1075 | 630 | 1122 | 0 | 343,412 | 68,426 | 115,145 | 235 |
| 3_sport | 487 | 292 | 527 | 477 | 799 | 0 | 191,926 | 49,291 | 105,705 | 200 |
| 4_book | 550 | 298 | 629 | 540 | 883 | 0 | 249,861 | 52,733 | 106,437 | 207 |
| 5_military | 230 | 182 | 302 | 222 | 417 | 0 | 103,046 | 23,659 | 41,489 | 96 |
| 6_computer | 230 | 67 | 111 | 220 | 299 | 0 | 247,323 | 15,982 | 37,393 | 84 |
| 7_space | 203 | 168 | 238 | 199 | 366 | 0 | 82,494 | 20,301 | 22,337 | 70 |
| 8_politics | 214 | 183 | 288 | 203 | 395 | 0 | 312,754 | 21,187 | 31,876 | 82 |
| 9_nature | 474 | 287 | 437 | 467 | 863 | 0 | 219,076 | 40,830 | 81,025 | 175 |
| 10_culture | 159 | 80 | 106 | 159 | 277 | 0 | 58,258 | 11,988 | 23,752 | 56 |
| **Total** | 4062 | 2524 | 5289 | 3911 | 6731 | 0 | 2,218,729 | 398,355 | 695,893 | 1498 |
