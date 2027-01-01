# Sprint 4 — Club squad needs analysis

**Status:** Done (2026-12-31), marked done by the product owner. All six stories are built and tested. The product owner approved Story 4.3 and
confirmed the weights of Story 4.4 on 2026-12-30. Stories 4.5 and 4.6 were corrected after an independent review (2026-12-31).

**Sprint goal:** given a Premier League club, the system returns its top 3 to 5 recruitment needs, each with a type, a score
calculated in Python and the evidence behind it.

| # | Story | Priority | Status |
|---|---|---|---|
| 4.1 | Squad snapshot | Must | Done (2026-12-26) |
| 4.2 | Depth, dependency and succession | Must | Done (2026-12-26, revised 2026-12-28 after an independent review) |
| 4.3 | Quality against peers | Must | Done, approved by the product owner (2026-12-30) |
| 4.4 | Ranked needs | Must | Done; weights confirmed by the product owner (2026-12-30) |
| 4.5 | Backtest | Should | Done (2026-12-30), corrected (2026-12-31). Result: worse than the baseline (original: not shown to be better) |
| 4.6 | Thin shortlist | Should | Done (2026-12-30), corrected (2026-12-31) |

## Story 4.1: squad snapshot

**Data as of 2026-07-06** (Transfermarkt version 679).

**Built**

- `notebooks/squad_snapshot.ipynb` (module). `squad_snapshot("Brentford", "2026-07-06")` returns the club's candidates with their
  decisions, and the conflicts. `build_snapshots` does all 20 clubs in about 2 seconds.
- `notebooks/12_squad_snapshot.ipynb` (run) and `notebooks/test_12_squad_snapshot.ipynb` (69 tests).
- `data/clean/679/squad_snapshot.parquet` and `squad_snapshot_conflicts.parquet` (gitignored). `load_squad_snapshot()` reads the first.
- `docs/squad_snapshot_report.md`, `squad_snapshot_dictionary.csv` (44 columns), `squad_snapshot_conflicts.csv`,
  `youth_club_crosswalk.csv`.

**How a player is decided**

1. Every dated table is cut at the snapshot date.
2. The latest transfer says where the player is. Without a transfer, the club listing does (or the last match, for a past date).
3. The player is `included`, `excluded` or `review`, with one of 21 reasons. `review` means the sources disagree and the data
   can't settle it. Those players are not in the squad until a person confirms.

**Results**

- 1,900 candidates at 20 clubs: 788 in a squad, 1,050 excluded, 62 to review. No player is in two squads.
- 651 conflicts recorded: 589 settled by a stated rule, 62 open.
- **The 127 listed players with a transfer elsewhere:** 72 have left (31 released, 25 moved, 15 loans ended, 1 retired). The other
  55 only moved to their own club's youth side: 53 stay in the squad and 2 are in review for other reasons.
- **The 77 arrivals that are not listed:** all 77 are now in their new club's squad.
- **Brentford:** 41 in the squad, 3 to review (Mee, Maghoma, Olakigbe). Every Brentford transfer since July 2025 was checked
  against its decision, row by row in the run notebook.
- **Past dates:** in six summers (2020 to 2025), 96.4% to 99.7% of the players a club used in its next 60 days, later arrivals left
  out, were in its snapshot.
- **15 random clubs (2026-12-26, seed 20261226):** the squads and review lists were rebuilt from the raw CSVs by a separate script
  that uses none of the project's code. It follows the same rules, so it checks the code, not the rules. All 15 matched, as did the
  saved table, and every matched FBref player with 2025/26 league minutes at those clubs has a decision. The check also found Raúl
  Jiménez (sold by Wolves in 2023, back for free in 2026) labelled a loan return. He is now a signing; no squad changed.

**Acceptance criteria**

| Criterion | Evidence in `test_12` |
|---|---|
| AC1 any club, any date | `test_one_club_equals_its_part_of_the_whole`, `test_club_names`, `test_clear_errors` |
| AC2 every player has a decision | `test_every_candidate_has_one_decision_and_reason`, `test_nobody_disappears` (recounted from the source tables) |
| AC3 transfers applied to the date | `test_boundary_day_is_applied_and_the_day_before_not`, `test_squad_follows_the_latest_transfer`, `test_named_cases` |
| AC4 conflicts recorded | `test_review_means_an_unresolved_conflict`, `test_listing_disagreements_are_all_recorded` |
| AC5 traceable | `test_transfer_rows_point_to_the_raw_file` (compared with the raw CSV) |
| AC6 missing data flagged | `test_missing_fields_match_the_empty_cells`, `test_loan_end_is_not_a_contract_date`, `test_uncovered_league_minutes_are_not_zero`, `test_minutes_match_the_feature_table` |
| AC7 no future leakage | `test_the_future_cannot_change_a_past_snapshot`, `test_past_snapshot_uses_no_undated_field` |
| AC8 known issues reconcile | `test_known_issues_reconcile` |
| AC9 reproducible, raw data unchanged | `test_same_input_same_output_and_one_squad_each`; hashes of three raw CSVs compared in the run notebook |
| AC10 documented and tested | `test_docs`; 69 tests pass |

**What the data turned out to be like**

- **The club listing is often months old.** Brennan Johnson is still listed at Tottenham after his January 2026 move.
- **The contract date is sometimes the end of a loan.** 33 players back from a loan (or in review) have one, e.g. Ji-soo Kim. The
  date is left empty.
- **Filtering on `last_season = 2025` loses players** who spent the season on loan in a league without appearance data, e.g. Toby
  Collyer. The snapshot doesn't use that filter.
- **Zero minutes can be false.** 68 squad players were at a club whose league has no appearance rows (`minutes_status = partial`),
  so their minutes are a minimum. 169 have no minutes data at all.

**Assumptions**

- A dated transfer beats the undated listing (accepted by the product owner on the plan, 2026-12-26).
- A free move back to a club left without a fee at most three years before is a loan return. The data has no loan flag, so this is
  inferred. A player the club had sold is a signing.
- A role needs 5 starts this season; otherwise the profile position is used.
- A player out on loan is excluded, because the club can't field him.

**Known limitations**

- Squads include youth-side players (`youth_side`), so they are larger than a first-team squad. Listed academy players without a
  transfer are not marked as youth.
- A past snapshot has no contract dates: the data keeps only today's. A backtest can't use them.
- A sale that Transfermarkt doesn't record looks like an open loan, so it lands in `review`.
- The data doesn't record deaths. Diogo Jota, who died in July 2025, appears in Liverpool's review list; he is not in the squad.
- Transfers after 6 July 2026 are missing.

**Open for the product owner**

- The 62 `review` players, listed in `docs/squad_snapshot_report.md`. Researched on 2026-12-28 from public sources:
  `docs/squad_review_proposals.csv` proposes 30 included, 29 excluded and 3 unresolved (Amissah, Figueroa, Mbete), each with
  evidence and links. Every proposal was checked a second time against the official 10 June 2026 league lists or the exit reports,
  with no contradiction (`second_check_2026_12_28`). The 3 unresolved have no public evidence for 6 July. **Nothing is applied**: `approved_decision` is empty until the product owner fills it. None of the 30 has
  proven minutes, so applying them would not add proven depth.

**Retrospective**

- *Went well:* checking Brentford's transfers by hand found a labelling error (Josh Dasilva re-signed as a free agent but was
  labelled a loan return) that the tests had missed. It now has a test.
- *To improve:* the first version showed 0 league minutes for players from leagues without data. Every "0" needs the question
  "known or unknown?".

**How to run** (from the repo root, after `05_ingestion` and `06_player_features`)

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/12_squad_snapshot.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_12_squad_snapshot.ipynb
```

## Story 4.2: depth, dependency and succession

**Data as of 2026-07-06** (Transfermarkt version 679); minutes from 2025/26.

**How it was built.** Four read-only investigations (depth, dependency, succession, validation) ran on the real data first. Their
reports disagreed on the role list, on what "proven" means, and on how to count players with no appearance rows. The product owner
decided:

- 9 depth roles;
- proven means 900+ league minutes anywhere, with a league tier;
- unused Premier League substitutes have 0 known minutes;
- the default thresholds are used and reviewed here.

The acceptance criteria (AC1 to AC8) are in `docs/backlog.md`.

**Built**

- `notebooks/squad_depth.ipynb` (module).
  - `squad_depth("Brentford", "2026-07-06", data)` returns four tables:
    - players: role, minutes tier, key player, age risk, contract runway and successor;
    - roles: depth, dependency, succession, flags and confidence;
    - findings: rule, severity, certainty and explanation;
    - a club summary.
  - `build_depth` does all 20 clubs in about 8 seconds.
  - Every setting is in one cell.
- `notebooks/13_squad_depth.ipynb` (run) and `notebooks/test_13_squad_depth.ipynb` (109 tests).
- `data/clean/679/squad_depth_{players,roles,findings,summary}.parquet` (gitignored), read with `load_depth()`.
- `docs/squad_depth_report.md`, `squad_depth_dictionary.csv` (every column of the four tables), `squad_depth_findings.csv`.

**Method in brief**

- **Roles.**
  - Lineup positions are mapped to 9 roles. Left and Right Midfield count as wing-backs in a game where the team started three or
    more centre-backs, and as wingers otherwise.
  - The primary role is the most frequent role in this season's starts (at least 5); otherwise the Story 4.1 role is used.
  - A secondary role needs 5 or more starts and at least 20% of the player's starts.
- **Depth.** Proven players against a target of twice the club's own starters per game in the role (2 for a goalkeeper). A
  secondary role counts 0.5. A goalkeeper also counts if he was proven in one of the last 3 seasons.
- **Dependency.**
  - It uses this season's Premier League minutes, by the position played in each game.
  - **Load:** the top player's share of the minutes available.
  - **Effective players:** 1 / Σ share², per slot.
  - **Departure gap:** the share of the minutes played by players who have left.
  - **Single point of failure:** the top squad player carried 85% or more of the minutes and no other squad player covering the role
    is proven.
- **Succession.**
  - A **key player** has 1,500 or more league minutes at the club.
  - A key player is **at risk** when he is aged 30 or over (goalkeepers 34), or his contract ends within 12 months.
  - His **successor** is a squad player covering the role who is below the watch age, not on a contract ending within 12 months
    and, for an ageing player, at least 3 years younger. Successors are assigned one to one by an optimal matching.
  - **`cover_if_lost`** says what is left without him: `short` (fewer proven players than starting places), `starters_only` or
    `full`. A named successor alone doesn't mean enough cover.
- **Findings.** 10 rules, each with a stated severity. Certainty is `measured`, `partial` (a number behind the finding is
  unknown) or `indicative` (a past date).
- **Not used, because the data can't support them:**
  - Injuries and availability: matchday absences can't be told apart from rotation, AFCON or suspension.
  - Wages, contract options and player intentions.

**Results (2026-07-06)**

- **Rows:** 180 role rows; every squad player is in one role (no `unassigned` on the reference date).
- **Minutes tiers** of the 788 squad players: 367 proven (323 in the Premier League, 26 in the other big-5 leagues, 18 elsewhere), 65
  possibly proven, 187 light, 66 unused substitutes and 103 unknown.
- **Findings:** 183 in total (20 high, 129 medium, 34 low). They include:
  - 5 single points of failure: Bournemouth, Everton and Palace at left-back, Brentford at right-back, Man City at centre-forward;
  - 20 departure gaps (e.g. Burnley goalkeeper 92%, Fulham centre-forward 68%, Liverpool right wing 58%);
  - 17 succession gaps (7 high).
- **Key players:** 221; 56 are at risk (42 with a proven successor, 5 with only an unverifiable one, 9 gaps). Without the player, 8 roles
  are `short`, 39 `starters_only` and 9 `full`; 27 of the 47 successors are already regulars; 44 contracts end within 12
  months; 5 key players have no usable contract date.
- **Confidence:** 73 roles high, 86 medium, 21 low.
- **Reconciliation:** role minutes equal a plain sum of the appearances at every club (difference 0). League minutes split by league
  equal Story 4.1's `minutes_league`.
- **Brentford** (checked against the raw CSVs, not the project's code):
  - 37,587 Premier League minutes both ways.
  - Right-back: Kayode 3,264 and Hickey 108, so Kayode is a single point of failure.
  - Centre-back: depth 3 of 4 (Ajer, Collins, van den Berg).
  - Centre-forward: Thiago played 3,287 of the minutes and is the only proven striker. Schade covers it as a secondary role, so it
    is shown as concentration, not as a single point of failure.
  - Henderson (36, contract to 2027) can be followed by Janelt and Jensen (30.5, contract to 2027) by Yarmolyuk, who is already a
    regular.
- **Liverpool:**
  - Centre-back: Konaté (left) played 3,100 of the 6,742 minutes (46%). Van Dijk (35, contract to 2027) has a proven successor in Jacquet
    (1,673 minutes in Ligue 1), but without him one proven player is left for two places, so it is a succession gap.
  - Right wing: Salah (left) played 58% of the minutes and no proven player is left in the role.
- **Past dates (2021-07-06, 2024-07-06) and a mid-season date (2025-08-25):**
  - Contract dates are unknown on every row, succession is age only, and every finding is `indicative`.
  - The data cut at each date gives the same result.
  - Many squad players have no primary role on past dates (341 and 240), so those clubs' roles are low confidence.
  - The mid-season date scales the thresholds pro rata (47 minutes after 2 games) and is low confidence everywhere.

**Acceptance criteria**

| Criterion | Evidence in `test_13` |
|---|---|
| AC1 every club, every role | `test_every_club_has_every_role`, `test_empty_role_is_a_row_without_shares`, `test_clear_errors` |
| AC2 proven needs known minutes | `test_minutes_tier` (10 cases), `test_unknown_minutes_are_never_zero_or_proven`, `test_unused_substitutes_sat_on_a_premier_league_bench`, `test_named_minutes_cases` |
| AC3 counted once | `test_every_squad_player_once`, `test_the_snapshot_is_the_source_of_truth`, `test_review_and_excluded_players_are_not_counted`, `test_players_at_two_clubs`, `test_past_roles_missing_are_visible`, `test_primary_and_secondary_roles` |
| AC4 dependency traceable | `test_minutes_reconcile_with_appearances`, `test_role_minutes_split_into_kept_left_and_review`, `test_shares_are_between_0_and_1`, `test_dependency_shares_and_departure_gap`, `test_single_point_of_failure_needs_load_and_no_proven_backup`, `test_named_dependency`, `test_palace_wing_backs_are_full_backs`, `test_game_role_reads_wing_backs_from_the_back_three` |
| AC5 succession | `test_who_can_be_a_successor`, `test_successor_preferences`, `test_cover_if_lost`, `test_cover_if_lost_column`, `test_key_player_rule`, `test_contract_runway`, `test_age_risk`, `test_successor_tier`, `test_successors_are_one_to_one_and_younger`, `test_successor_gap_and_secondary_role`, `test_contracts_are_never_filled`, `test_at_risk_rule`, `test_named_succession`, `test_past_succession_is_age_only` |
| AC6 evidence and confidence | `test_findings_are_exactly_what_the_rules_give` (three dates), `test_unknown_minutes_are_not_printed_as_zero`, `test_every_finding_has_evidence`, `test_explanation_numbers_equal_the_columns`, `test_finding_rules_hold`, `test_confidence_rules`, `test_in_season_date_is_flagged` |
| AC7 no leakage, reproducible | `test_one_club_equals_its_part_on_other_dates`, `test_future_cannot_change_a_past_assessment` (cut data, and invented future appearance, lineup, transfer, valuation and profile changes), `test_past_uses_only_dated_rows`, `test_same_input_same_output_in_any_row_order`, `test_one_club_equals_its_part_of_the_whole` (Brentford, Liverpool, Wolves), `test_saved_tables_equal_a_rebuild` |
| AC8 documented and tested | `test_docs`, `test_brentford_demo`; Brentford and Liverpool checked by hand in the run notebook; 109 tests pass |

**Known limitations**

- The data stops on 6 July 2026, in the summer window, so departure gaps are a lower bound.
- Lineup positions are formation slots, so the Defensive/Central Midfield split is merged and a wing-back is inferred from the
  number of centre-backs.
- Minutes in the Championship and other leagues without appearance rows are unknown, so many loan returners and signings are
  `possibly_proven` or `unknown`.
- Past dates have no contract dates, and up to 36% of their squad players have no role.
- The thresholds are defaults. With a hard 900-minute cut, a player on 868 minutes is not proven, so the minutes are always shown.
- Severity is by rule. Several findings can describe the same player (e.g. ageing and expiring); Story 4.4 will weigh them.

**Independent review (2026-12-28)**

Three subagents (AI, not people) checked the story: player research, recruitment analysis, and code review. The code reviewer
recomputed the core numbers from the raw CSVs without the module: 19,440 comparisons, 0 differences. Fixed since:

- **Run notebook:** the Brentford demo cell called Manchester United, so two later cells failed and CI would have stopped.
- **Successor assignment:** greedy matching gave Jensen a false gap. It is now an optimal matching.
- **Successors with an expiring contract** were allowed (e.g. Martinelli for Trossard). They no longer are.
- **`covered` promised too much.** It is now `proven_successor`, with `cover_if_lost` and `successor_is_regular` beside it.
- **Severity:** a depth gap is high when the starting places can't be filled (adds Everton left wing, Man United central midfield
  and West Ham attacking midfield). A succession gap is high only with a high age or a contract ending within 12 months.
- **Age evidence** used the age at the start of the season; it now uses the age on 6 July, as the rule does.
- **Text and types:** unknown minutes were printed as 0 in one finding; `value` and `threshold` depended on the request on past dates.
- **Tests:** the old ones missed or only noticed through the saved files 19 of 26 deliberate errors. The suite now has
  109 tests, and rule tests catch all 34 deliberate errors tried (those 26 plus 8 for the new rules).

**Decided by the product owner (2026-12-28):** goalkeeper ages are 34 (watch) and 36 (high), instead of 32 and 34, because the data
shows a clear fall only from 36. Pickford and Emiliano Martínez are no longer at risk (58 to 56 players), and findings go from 191
to 183. Outfield ages stay 30/32: the fall starts at 31, so 30 gives a year's notice.

**Open for the product owner**

- Review the other settings (target, secondary weight, ages, key-player minutes, single-point-of-failure load, departure gap) and the
  evidence for them in `docs/squad_depth_report.md`.
- New proposed stories:
  - **P6:** `appearances.red_cards` is 0 for every 2025/26 Premier League row, while the match events show 44.
  - **P7:** two small Story 4.1 issues (the Brentford demo cell shows Manchester United; "Leeds" on 2025-07-06 gives the wrong
    error).

**For Story 4.4:** never add findings up. Several describe the same player or hole, so take the worst per cause and one succession
entry per player.

**Retrospective**

- *Went well:* the four investigations disagreed in useful ways (the role list, what "proven" means, how to count unused
  substitutes), and settling that before coding avoided rework. Shuffling every input table and rebuilding gave identical output on
  the first try.
- *To improve:* the first explanation for a succession gap said "no successor", even though Everton's Campbell had already been
  assigned to Keane. Explanations now name the players considered. A run
  notebook edited after the tests passed also went unnoticed: rerun it last, before calling a story done.

**How to run** (from the repo root, after `05_ingestion`, `06_player_features` and `12_squad_snapshot`)

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/13_squad_depth.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_13_squad_depth.ipynb
```

## Story 4.3: quality against peers

**Data as of 2026-07-06** (Transfermarkt version 679; FBref-derived tables of Sprint 3). Output is of the 2025/26 season.

**Built**

- `notebooks/squad_quality.ipynb` (module). `squad_quality("Brentford", "2026-07-06", data)` returns three tables: roles, metrics and
  findings. All 20 clubs take about 1 second once Story 4.2's squads are built.
- `notebooks/14_squad_quality.ipynb` (run) and `notebooks/test_14_squad_quality.ipynb` (83 tests).
- `data/clean/679/squad_quality_{roles,metrics,findings}.parquet` (gitignored), read with `load_quality()`.
- `docs/squad_quality_report.md`, `squad_quality_dictionary.csv`, `squad_quality_findings.csv`. The metric values of all clubs stay in
  the gitignored tables, because the FBref licences allow no redistribution; the docs hold ranks and indices, plus the role totals
  of the two demo clubs.

**Method in brief**

- **Output of a role:** everyone who played it at the club last season. FBref has season totals only, so a player's stats are split
  over his roles by minutes.
- **Scored metrics** with fixed weights per role, e.g. centre-forward: npxG 40, non-penalty goals 30, expected assists 20,
  progressive passes received 10.
- **Noise:** each value is pulled toward the league mean by the Story 2.3 method. The index is 0 at the league average and 1 at one
  standard deviation between clubs. `p_bottom` is the chance that the role is really in the bottom quarter (4,000 draws).
- **Peers:** the 5 clubs just above in the official table. `gap_to_club` compares the role with the club's own other roles.
- **Squad view:** the same numbers for the players now in the squad.
- **Defensive volume isn't scored.** Better clubs make fewer tackles and interceptions, partly because they have the ball, and with
  passing volume held constant no role shows a clear positive link. It is shown as context.

**Results (2026-07-06)**

- **Rows:** 180: 174 ranked, 6 `thin_role`. 44 weak, 19 below their peers, 67 level, 44 strong.
- **Findings:** 68 (15 high, 31 medium, 22 low). High ones are at Burnley (5), West Ham (4), Everton (2: right-back and right wing), Wolves (2),
  Sunderland (right wing) and Tottenham (central midfield).
- **Brentford (9th):** left-back is the clear weak spot: 17th of 20, 1.61 below the clubs just above, 70% likely to be really in the
  bottom quarter. Centre-back is 16th, but only 35% likely. The attack is 7th to 8th.
- **Liverpool (5th):** 1st to 7th in every outfield role. Goalkeeper is 15th, but low confidence.
- **Confidence:** 15 roles high, 122 medium, 43 low.

**Checks**

- Role minutes equal Story 4.2's at every club (difference 0).
- A separate script, using none of the project's code, recomputed every raw value of the 9 FBref metrics and of goals conceded from the raw
  Transfermarkt CSVs and Sprint 3's cleaned FBref tables: 1,059 checks, 0 differences. The goalkeeper metrics were not in it. It follows the same
  rules, so it checks the code, not the rules.
- Past dates give the same result on data cut at the date, including one when other leagues were still playing (30 May 2023).
- **The index is stable:** the correlation with the same club's index a season later is 0.63 to 0.83 for outfield roles. A weak role is
  weak again 43 to 62% of the time, against 10 to 14% for the others.
- **It depends little on the judgement settings:** with equal weights, or without each role's heaviest metric, 42 and 38 of the 44
  weak roles stay weak.
- 18 deliberate errors were put in the module. The first version of the tests missed 6 of them; the tests were extended and now catch all 18.

**Acceptance criteria** (in `docs/backlog.md`; worded to match the approved scope on 2026-12-30)

| Criterion | Evidence in `test_14` |
|---|---|
| AC1 every club, every role | `test_every_club_has_every_role_ranked_or_with_a_reason`, `test_clear_errors` |
| AC2 traceable | `test_the_index_is_the_weighted_sum_of_its_metrics`, `test_raw_values_reconcile_with_the_sources`, `test_keeper_stats_match_the_raw_file` |
| AC3 peers | `test_peers_follow_the_official_table`, `test_gaps_recompute`, `test_points_deduction_counts` |
| AC4 noise-aware | `test_values_are_pulled_toward_the_league_mean`, `test_noise_and_context`, `test_defensive_volume_never_moves_the_index`, `test_volume_evidence_supports_leaving_it_out` |
| AC5 two views | `test_squad_view_uses_the_squad_only`, `test_named_squad_cases`, `test_squad_takes_the_most_used_players_until_the_places_are_filled` |
| AC6 missing data | `test_missing_data_is_flagged_never_filled`, `test_goalkeepers_before_2024_are_not_measured`, `test_a_missing_metric_is_left_out_not_zero`, `test_estimated_xg_is_shown` |
| AC7 no leakage | `test_the_future_cannot_change_a_past_result`, `test_an_unfinished_league_counts_for_minutes_only`, `test_later_games_of_a_running_season_change_nothing`, `test_invented_future_rows_change_nothing`, `test_any_row_order_gives_the_same_result`, `test_one_club_equals_its_part_of_the_whole` |
| AC8 findings | `test_finding_rules`, `test_findings_are_exactly_what_the_rules_give`, `test_explanations_use_the_numbers_of_the_row`, `test_finding_text` |
| AC9 documented and tested | `test_docs`, `test_brentford_demo`; hand check in the run notebook |

**Known limitations**

- **Output is not ability.** It also reflects the team. Relegated clubs are weak nearly everywhere, so read `gap_to_club` too.
- **Defending is measured weakly.** Goals conceded is a team number, nearly the same for every defender at a club.
- **Goalkeepers are hardly measured.** One season of saves can't be told from chance (6 to 9% signal), so they are always low confidence.
  Before 2024/25 the approved tables have no goalkeeper stats, which matters for the 4.5 backtest.
- The progressive, aerial and post-shot stats cover only the first half of 2025/26, so most roles are medium confidence.
- The bottom quarter always holds 5 of 20 clubs. Use `p_bottom` and the gaps to judge how bad a role is.
- **Some npxG is estimated.** For 82 player rows of 2025/26 (6% of the league's minutes) the source has no usable npxG, so Story 3.4's model
  estimate stands in. 14 roles where it covers a quarter or more of the minutes are flagged `estimated_xg` (Arsenal attacking midfield:
  48%). Leaving the estimates out would change the status of 2 of the 120 roles that score npxG (Fulham and Tottenham left wing).
- The squad view isn't adjusted for league strength (P2), and signings bring the numbers of their old team.

**Decided by the product owner (2026-12-30):** the implementation is approved as built, weights and settings included, subject to the
limitations above. The 18 lines pasted with the original goal were never received and no longer count.

**Final review (2026-12-30, after the approval):** checking the criteria against the code showed that the estimated npxG was used without
being shown. `estimated_xg_share` and the flag were added; no index, rank, status, severity or confidence changed.

**Open for the product owner**

- Proposed story **P8**: goalkeeper stats before 2024/25, which needs a new approved source.

**For Story 4.4:** a weak role here and a depth gap or departure in Story 4.2 can be the same hole, so don't add them up blindly.

**Retrospective**

- *Went well:* testing the obvious idea first (more tackles = better defender) showed that it points the wrong way, before it got
  into a score.
- *To improve:* the first leakage tests used only 6 July dates, when every league is over, so they could not see a leak from a league
  still playing. Test dates should be chosen for the case they must catch. The criterion
  "never filled" was also written without checking it against the xG estimate.

**How to run** (from the repo root, after `05`, `06`, `08`, `09` and `10`)

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/14_squad_quality.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_14_squad_quality.ipynb
```

## Story 4.4: ranked needs

**Data as of 2026-07-06** (Transfermarkt version 679; FBref-derived tables of Sprint 3). Minutes and output are of the 2025/26 season.

**Weights and thresholds: confirmed by the product owner (2026-12-30).**

**Built**

- `notebooks/squad_needs.ipynb` (module). `squad_needs("Brentford")` returns three tables: needs, components (all 9 roles) and targets.
  It reads the saved tables of Stories 4.2 and 4.3 and measures nothing again. All 20 clubs take under a second.
- `notebooks/15_squad_needs.ipynb` (run) and `notebooks/test_15_squad_needs.ipynb` (122 tests; 110 before the review fixes).
- `data/clean/679/squad_needs.parquet` (71 needs), `squad_needs_components.parquet` (180 roles), `squad_needs_targets.parquet` (201 key
  stats). All gitignored, read with `load_needs()`.
- `docs/squad_needs_report.md`, `squad_needs_dictionary.csv` (every column), `squad_needs.csv`. The thresholds of the key stats are in the docs for
  Brentford only, because the FBref licences allow no redistribution; the gitignored tables have them for every club.

**Method in brief**

- **One need per role**, so a club can't get the same need twice or two that contradict each other. Roles the club hardly uses are left out.
- **Three components**, each 0 to 1 times its maximum points: quality (70), depth (60), succession (40).
- **Score = the largest + 25% of the other two** (at most 95). The parts aren't simply added, because a weak role, a depth gap and a
  departure are often the same hole.
- **Type:** an open starting place is always a `starter_upgrade`; otherwise the leading component decides.
- **Priority:** high from 45, medium from 25, else low. Every club gets 3 needs; a fourth and fifth only from medium up.
- **Ties:** leading points, then confidence, then the weaker role, then a fixed role order.
- **Confidence** is that of the story behind the leading component, and lower when the current squad can't be compared or the only
  successor has unknown minutes.
- **Target profile:** age band, minutes and up to 3 key stats, taken from this season's Premier League players in the role.

**Weights and the reasoning** (every setting is in `NEED_SETTINGS`; the full list is in the report)

| Setting | Value | Why |
|---|---|---|
| Most points | quality 70, depth 60, succession 40 | A weak starter costs points every week. A missing backup costs points only when someone is out. Succession usually leaves up to a year, and a new contract can solve part of it. |
| Share of the other two | 25% | They often describe the same hole, but two problems should rank above one. |
| Quality | league 40%, clubs just above 30%, own other roles 30% | The league average is the plainest sign of weakness. The other two show what it takes to climb and what to fix first. |
| Full quality points | 2 standard deviations below | Close to the worst seen (-2.3 and -2.5), so only the weakest roles get them. |
| Depth | open starting place 30%, backup cover 40%, minutes that left 15%, reliance on one player 15% | Cover is the basic question of depth. An open place is more serious but rarer. The last two add urgency to a gap; they aren't gaps by themselves. |
| Succession urgency | high age 0.7, watch age 0.4, contract within 12 months 0.5 | A contract can be renewed, age can't. |
| Succession exposure | no successor 1, unknown minutes 0.8, emerging 0.6; proven successor 0.6 / 0.3 / 0.1 by what is left | How much is lost if the player goes. |
| Low confidence | quality or depth points halved | Weak evidence shouldn't top a ranking. |
| Priority | high 45, medium 25 | 25 is about one missing backup (24 points); 45 is about an open starting place (42 points). |
| Key stat level | starter 60th percentile, successor 50th, backup 40th | A starter must also be at least at the current squad's level. |

**Results (2026-07-06)**

- **71 needs at 20 clubs** (3 to 5 each): 16 high, 43 medium, 12 low priority. 38 starter upgrades, 25 depth, 8 succession. Confidence: 22 high,
  45 medium, 4 low.
- **Highest scores:** Burnley centre-back (60.1), Everton left wing (58.8), Fulham centre-forward (58.8), Sunderland right wing (58.1).
- **No strong need:** Chelsea and Leeds get three needs that are all low priority.
- **Brentford:**

| # | Role | Type | Score | Priority | Confidence | Main evidence |
|---|---|---|---|---|---|---|
| 1 | Left-back | starter upgrade | 44.8 | medium | medium | 17th of 20, 1.61 standard deviations below the clubs just above. Three proven players, so numbers aren't the problem. |
| 2 | Right-back | depth | 36.1 | medium | high | Kayode played 95% of the minutes; no other proven player in the role. |
| 3 | Centre-back | starter upgrade | 16.7 | low | medium | 16th of 20; 3 proven against a target of 4. Listed because every club gets 3. |

**Checks**

- **Brentford by hand** (run notebook): ages, contracts and minutes of all 41 squad players equal the raw CSVs, and the three scores were worked
  out again without the module's functions.
- **All 180 roles:** the tests recompute every component and score from the 4.2 and 4.3 tables with the weights written out as numbers.
- **29 of the 31 roles with a high-severity finding** in Story 4.2 or 4.3 are needs. The other two score below their club's needs: Wolves
  centre-forward (4th) and Burnley right wing (8th).
- **How much the weights matter:** under 10 other settings, 15 to 20 of the 20 clubs keep the same first need, and 54 to 60 of the 60 top-3
  roles stay in the top 3. The top 3 is stable; the order inside it is less so.
- **The profiles are realistic:** each is met on role, age and minutes by 47 or more of last season's big-5 players. All key stats as well: a
  median of 11 for a starter upgrade, but only 1 for two of them (Bournemouth and Brentford centre-back).
- **32 deliberate errors** were put in a copy of the module. The first version of the tests missed 2 (the age limit from the player to follow, and
  leavers counted in the current squad's level); two tests were extended or added, and all 32 are now caught.
- Regression: `test_12` (69), `test_13` (109) and `test_14` (83) still pass. No completed story was changed.

**Acceptance criteria** (in `docs/backlog.md`)

| Criterion | Evidence in `test_15` |
|---|---|
| AC1 every club, 3 to 5 needs | `test_every_club_has_three_to_five_ranked_needs`, `test_number_of_needs`, `test_unknown_club_errors_on_the_real_clubs`, `test_unknown_club_and_bad_inputs` |
| AC2 traceable score | `test_scores_recompute_from_the_source_tables`, `test_points_add_up_to_the_score`, `test_quality`, `test_depth`, `test_succession`, `test_settings_are_consistent_documented_and_confirmed` |
| AC3 deterministic, ties | `test_ties`, `test_order_and_ties_on_the_real_clubs`, `test_same_input_same_output_in_any_row_order`, `test_one_club_equals_its_part_of_the_whole_and_the_saved_tables` |
| AC4 types, no duplicates or contradictions | `test_need_types`, `test_one_hole_is_one_need`, `test_an_open_starting_place_is_never_a_backup_or_succession_need`, `test_types_and_evidence_never_contradict` |
| AC5 reasons from the data, no target named | `test_reasons_use_the_numbers`, `test_reasons_use_real_values_of_the_club`, `test_no_target_is_named` |
| AC6 target profile | `test_age_band`, `test_target_stats`, `test_target_profiles_come_from_the_data`, `test_a_succession_target_is_younger_than_the_player_to_follow` |
| AC7 confidence and missing data | `test_confidence_follows_the_leading_evidence`, `test_missing_data_is_disclosed`, `test_unknown_quality_adds_nothing_and_is_said`, `test_confidence_and_missing_data_on_the_real_clubs` |
| AC8 weak needs labelled | `test_a_club_without_weaknesses_still_gets_three_low_needs`, `test_weak_needs_are_labelled_and_extra_needs_are_strong` |
| AC9 earlier stories reused, unchanged | `test_the_inputs_are_not_changed`; input files hashed before and after in the run notebook |
| AC10 documented and tested | `test_docs`, `test_no_fbref_thresholds_in_the_committed_files_except_the_demo`, `test_brentford_demo` |

**Known limitations**

- **The weights are judgement**, not fitted. Story 4.5 compared the ranking with what clubs did: it did worse than a simple baseline.
- **The data stops on 6 July 2026.** A need may already be solved, and later departures are missing.
- **Quality can miss a hole that a leaver made.** Liverpool's right wing gets 0 quality points because last season's output, 58% of its minutes
  from players who left, was strong and the current squad can't be compared. It is still their first need, through depth, and the need says so.
- **Every role counts the same.** The score doesn't say that a centre-forward matters more than a left-back.
- **Goalkeepers are hardly measured.** Their quality points are halved, and their profile has one stat, a team number.
- **Players with unknown minutes can hide depth.** They never count as proven; the need says how many there are.
- **A role just under half a starting place is left out** (Crystal Palace left wing: 1,701 of the 1,710 minutes needed).
- **No injury, wage or contract-option data**, and nothing about a new coach's plans.
- The profile isn't tactical fit (L4), has no price (L6) and no pressing stat.

**Decided by the product owner (2026-12-30)**

- **Weights:** kept as proposed, 70 / 60 / 40 for quality, depth and succession.
- **Priority:** high from 45, medium from 25. Brentford's left-back (44.8) stays medium.
- **An open starting place** is a starter upgrade, even when depth leads.

No other setting was changed, so the ranking is the one shown above.

**Retrospective**

- *Went well:* a trial run on all 20 clubs before writing the tests showed that Manchester United's midfield and Liverpool's right wing ranked too
  low, which led to the separate "open starting place" part.
- *To improve:* this also means the weights were set while looking at these 20 clubs, so the result on them proves nothing. The backtest
  must use other seasons. Reading the whole report found a wrong sentence (Crystal Palace's left wing) that no test had caught.

**How to run** (from the repo root, after `13` and `14`)

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/15_squad_needs.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_15_squad_needs.ipynb
```

## Story 4.5: backtest

**Data as of 2026-07-06** (Transfermarkt version 679; FBref-derived tables of Sprint 3). Summers 2018 to 2025.

**Answer: worse.** The needs ranking matches what clubs then signed less often than simply naming the three roles clubs sign most often. This is the corrected
result of 2026-12-31. The original answer, of 2026-12-30, was "not shown to be better".

**Built**

- `notebooks/squad_backtest.ipynb` (module), `16_squad_backtest.ipynb` (run, 8 to 10 minutes) and `test_16_squad_backtest.ipynb` (133 tests; 67 before the
  review fixes).
- `data/clean/679/squad_backtest_{needs,signings,results,summary,robustness}.parquet` (gitignored). `load_backtest()` gives the corrected version,
  `load_backtest("original")` the first one.
- `docs/squad_backtest_report.md`, `squad_backtest_dictionary.csv`, `squad_backtest_results.csv`.

**Method in brief**

- **Needs:** all 9 roles of each club by the Story 4.4 order, on 30 June (26 July in 2020), with the confirmed weights.
- **Clubs:** the 17 a year that stay in the league: 136 club-seasons of 24 clubs. 2025/26 is left out, because its window isn't in the data and
  the weights were set while looking at it.
- **Outcome:** senior signings (21 or older, or worth 5 million euros or more) after that date and up to 10 October. Loans in count. Loan returns
  and moves from the club's own youth side don't. In the corrected version, loans made permanent and players who were at the club anyway don't either.
- **Main metric:** precision@3, the share of the top 3 roles in which the club then signed someone.
- **Main baseline:** popularity, the roles clubs signed most often in earlier summers.
- **Verdict:** `better` only if the 95% interval of the difference is entirely above 0 (bootstrap by club).
- **Rules first:** the design and its unit tests were committed (`844684e`) before the first comparison (`9199313`). The later commits up to
  `f06a7c3` changed no rule, metric or seed. The correction changed who counts as a signing and who is in the squad, after the result was known.

**Results** (136 club-seasons, 408 top-3 roles)

| Precision@3 | Original | Ranking minus this | Corrected | Ranking minus this |
|---|---|---|---|---|
| **Needs ranking** | 48.5% | | **45.1%** | |
| Popularity (main baseline) | 54.4% | -5.9 (-11.5 to 0.0): not shown to be better | 54.2% | **-9.1 (-15.4 to -2.5): worse** |
| Headcount (fewest players per place) | 46.3% | +2.2 (-2.7 to +7.3): not shown | 42.9% | +2.2 (-3.1 to +7.6): not shown |
| Random | 43.1% | +5.4 (+1.1 to +9.7): better | 41.4% | +3.7 (-1.0 to +8.5): **not shown** |

**What was wrong.** Transfermarkt ends a loan on 30 June and dates the purchase 1 July or later. So a player on loan who was then bought (Cunha, Wolves 2023) was missing
from the squad on the needs date, which made up a need, and his purchase then "filled" it. 43 of the 633 counted signings drop out and 4 genuine re-signings that had been read as
loan returns come in. 47 players are put back into their squads, and the top 3 differs in 22 of the 136 club-seasons. Nothing else changed.

**How far to trust the correction.** Its rules were written down before the corrected result was computed, but a reviewer had already tried a rough version
(44.1% against 53.4%), so the direction was known. It isn't a test fixed in advance.

In the corrected version:

- **The verdict no longer depends on the seed:** `worse` with all 20 other seeds (original: 8 of 20).
- **The ranking is no longer shown to beat a random choice** on precision@3 or recall@3, only on AUC.
- **18 of 19 variations also say `worse`.** With left and right merged it is +1.5 (-4.3 to +7.3), not shown to be better, so part of the gap comes from asking for the right side.
- **By summer** it runs from -19.6 (2022) to +13.7 (2025). 17 clubs a year are too few to read much into one summer.
- **High-priority needs were followed by a signing in 64% of cases**, against 38% for the same roles at other clubs, but there are only 14 of them. Low-priority
  needs (225 of the 408) say nothing: 41.3% against 41.7%. This is a description, not a test.
- **Brentford, 2022 to 2025:** 4 of its 12 top-3 needs were followed by a signing (original: 5); popularity got 6 of 12.
- **Likely reason, not tested:** a team starts about two centre-backs and two central midfielders, so clubs buy more of them whatever their needs.
  The score measures how weak a role is, not how many players it takes.

**Checks**

- **Corrected version, recomputed twice without the backtest module:** by the agent that built it and by the session that merged it. Both give 184 hits for the ranking, 221 for
  popularity, 175 for headcount and 169 expected for random. The second check also rebuilt the needs of all eight summers from its own list of loans.
- **The original is kept:** its saved tables equal those published on 2026-12-30.
- **Original version, separate recomputation:** a script without the backtest module classified every arrival from the raw CSVs again. It gives 222 hits for popularity, as here, and 201
  instead of 198 for the ranking. It differs in 32 of 1,146 rows, all explained: 28 are moves to or from a youth side, which it doesn't recognise, and in 4 it started the season on
  1 August instead of 1 July. With the project's rule for those, it gives 198 and 222 of 408. The past needs themselves were taken from the saved table.
- **Leakage:** needs rebuilt from data cut at the date are the same, and invented later rows change nothing.
- **Deliberate errors:** 6 of 6 tried in the review were caught (among them needs dated 60 days later, and popularity seeing the current summer). 4 of 4 tried on the
  correction were caught too (today's profiles leaking in, youth sides ignored, no loan rule, loan players not put back).

**Acceptance criteria** (in `docs/backlog.md`)

| Criterion | Evidence in `test_16` |
|---|---|
| AC1 seasons and clubs | `test_eight_summers_of_17_clubs`, `test_staying_clubs`, `test_needs_dates` |
| AC2 no look-ahead | `test_needs_use_only_data_up_to_the_date`, `test_invented_future_rows_do_not_change_past_needs`, `test_popularity_does_not_see_the_current_or_later_windows`, `test_every_signing_is_dated_in_its_window`, `test_features_and_estimates_do_not_feed_the_ranking` |
| AC3 matching | `test_no_arrival_is_dropped_and_the_funnel_adds_up`, `test_outcomes`, `test_role_of_a_signing`, `test_signings_can_be_built_again` |
| AC4 verdict rule | `test_the_verdict_follows_the_fixed_rule`, `test_verdict_rule`; the order of the commits |
| AC5 all reported | `test_all_baselines_metrics_and_checks_are_reported` |
| AC6 confirmed ranking | `test_the_ranking_is_the_confirmed_one`, `test_the_ranking_itself_is_not_changed_by_the_signings` |
| AC7 reproducible | `test_same_results_in_any_row_order`, `test_compare_is_reproducible_in_any_row_order`, `test_docs_are_reproducible_and_complete` |
| AC8 demo | `test_brentford_demo`; hand check in the run notebook |
| AC9 documented and tested | `test_docs_are_reproducible_and_complete`, `test_every_column_has_a_meaning` |

**Known limitations**

- **Clubs don't always buy what they need**, so a signing shows what a club did, not what was right.
- **The sample is small.** It could find a true difference of about 9 points; a smaller one would probably be missed.
- **Past needs are poorer than today's:** no contract dates, no goalkeeper stats before 2024/25, and many squad players without a role.
- **Hindsight in the design can't be removed.** The people who chose the thresholds of Stories 4.2 to 4.4 had seen these seasons' data.
- **The data has no loan flag.** Loans are inferred from the pattern of moves, and a loan with a fee isn't recognised. Gündoğan and Begović (both 2024) look the same as loan
  returns; they are listed by hand, with public evidence. A few senior players who joined a youth side count.
- **Keeping a loan player in the squad uses later knowledge:** that he stayed. It can only spare the ranking a false need, and it still does worse. A strict variant (only deals
  within 7 days) gives the same verdict.

## Story 4.6: thin shortlist

**Data as of 2026-07-06** (Transfermarkt version 679; FBref-derived tables of Sprint 3). Stats are of the 2025/26 season.

**Built**

- `notebooks/shortlist.ipynb` (module). `shortlist("Brentford", need_rank=1, max_value_eur=40_000_000)` returns the need, the filters used, the count
  after each filter, the players and a note.
- `notebooks/17_shortlist.ipynb` (run) and `test_17_shortlist.ipynb` (142 tests; 95 before the review fixes).
- `data/clean/679/squad_shortlists.parquet` and `squad_shortlist_funnels.parquet` (gitignored), read with `load_shortlists()`.
- `docs/shortlist_report.md`, `shortlist_dictionary.csv`.

**Method in brief**

- **Need:** role, age band and minimum minutes come from Story 4.4. The caller can change them.
- **Role of a player:** Story 4.2's primary role, from the season's starts in club games. Left and Right Midfield count as full-back in a game with three or
  more centre-backs (corrected after the review, see below).
- **Filters, in this order:** big-5 player with FBref stats, role and side, age, league minutes, not in the club's squad or under review, market value.
- **Score (0 to 100):** the weighted mean of the player's percentiles on the role's stats, with the approved Story 4.3 weights. The comparison group is the big-5 players
  of the role with 900 or more minutes.
- **Missing stats** are left out and the other weights scaled up. Below 50% coverage a player gets no score and is counted.
- **Fewer than 10 matches** give a shorter list. No filter is loosened.

**Example: Brentford, need 1 (left-back, 22 to 28 years, 1,500 or more minutes), no budget**

2,680 players → 204 left-backs → 118 in the age band → 64 with the minutes → 63 not already at Brentford → 62 scored.

| # | Player | Club | Age | Market value | Score |
|---|---|---|---|---|---|
| 1 | David Raum | RB Leipzig | 28 | €25m | 85.4 |
| 2 | Romain Perraud | Lille | 28 | €7m | 84.3 |
| 3 | Pep Chavarría | Rayo Vallecano | 28 | €10m | 82.7 |
| 4 | Miro Muheim | Hamburger SV | 28 | €5m | 80.5 |
| 5 | Andrea Cambiaso | Juventus | 26 | €20m | 77.4 |
| 6 | Federico Dimarco | Inter | 28 | €50m | 77.3 |
| 7 | Alejandro Balde | Barcelona | 22 | €50m | 76.1 |
| 8 | Quentin Merlin | Rennes | 24 | €15m | 75.3 |
| 9 | Wesley | Roma | 22 | €40m | 75.1 |
| 10 | Jens Castrop | Mönchengladbach | 22 | €10m | 73.5 |

With a limit of €40m, Dimarco and Balde drop out, and Juan Miranda (73.1) and Lorenzo Bernasconi (72.9) come in.

**All 20 clubs:** 71 needs, each with 10 players (710 places, 127 different players). The smallest pool has 34 candidates (Everton right wing).

**Checks**

- **Separate recomputation:** a script without the project's modules took roles, ages, minutes and values from the raw CSVs. It gives the same players, order and
  scores for all 65 outfield needs. The 6 goalkeeper needs were not in it.
- **Same role everywhere:** all 448 Premier League squad players with a role based on starts have the same role here as in Story 4.2. Before the fix 24 didn't.
- **Deliberate errors:** 8 of 8 put back after the review were caught, among them the old role mapping (24 tests fail).

**Acceptance criteria** (in `docs/backlog.md`)

| Criterion | Evidence in `test_17` |
|---|---|
| AC1 ranked top 10 | `test_every_need_of_the_20_clubs_has_a_ranked_list`, `test_nobody_left_out_scores_higher`, `test_a_short_list_says_so_and_is_not_loosened` |
| AC2 funnel | `test_the_funnels_add_up`, `test_reconciles_with_the_profile_pool_of_story_44` |
| AC3 filters | `test_every_listed_player_meets_every_filter` |
| AC4 traceable score | `test_scores_recompute_from_the_feature_table`, `test_points_add_up`, `test_weights_are_the_approved_ones_scaled_to_one` |
| AC5 missing data | `test_missing_data_is_flagged`, `test_a_missing_stat_is_not_filled`, `test_too_few_stats_give_no_score_and_are_counted` |
| AC6 errors | `test_unknown_club_or_need`, `test_bad_requests_give_a_clear_error` |
| AC7 demo | `test_brentford_demo`; hand check in the run notebook |
| AC8 deterministic | `test_row_order_does_not_matter`, `test_one_club_equals_its_part_of_the_whole_and_the_saved_tables` |
| AC9 documented and tested | `test_the_docs_are_reproduced_exactly`, `test_the_report_and_dictionary`, `test_no_fbref_stat_values_in_the_committed_files` |
| AC10 inputs unchanged | `test_a_shortlist_changes_no_input` |

**Known limitations**

- **A shortlist is a place to start looking, not a recommendation to buy.** Unlikely targets, such as Real Madrid starters, are not removed.
- **Big-5 leagues only** (P1), with no adjustment for league strength (P2).
- **Market value is not a fee**, and there are no wages (L6), tactical fit (L4), projection (L5) or injury data.
- **Lists are hardly club-specific.** Two clubs that need the same role and age band get nearly the same names.
- **Defending is not in the score.** Goalkeepers are ranked on one team number, 20% of their approved weight, so their lists mean little.
- **A missing stat can lift a player** (João Mário, right-back: 67% coverage, flagged). Expected assists are missing for 41% of the regular players with two or more
  clubs in the season, against 1% with one club. 50 of the 710 places go to a player with a missing stat. Passing, carrying and aerial stats cover only the first half of 2025/26.
- **One role per player.** Valverde started 18 games on the right wing, 17 at right-back and 15 in central midfield, and is listed as a right winger. Wing-backs and
  the full-backs of a back four share one comparison group.

## Stories 4.5 and 4.6 together

- They were built at the same time by two subagents (AI, not people) in separate worktrees, then reviewed and merged: 4.5 first, then 4.6. Both only added files, so there
  were no merge conflicts.
- **One clash was found after the merge and fixed:** both modules had a function called `latest_values`, so loading the shortlist after the backtest broke the
  backtest's signings. The backtest's one is now `values_at_signing`, and `test_no_two_modules_share_a_name` in `test_17` guards against it, since the review for all 16 modules. No result changed.
- **The backtest tests which needs come first, not the shortlist.** No test shows yet that the listed players are good signings.
- **Full test suite after the merge (before the review fixes):** 810 tests in 16 notebooks pass (277 from Sprints 1 to 3, then 69, 109, 83, 110, 67 and 95 for Stories 4.1 to 4.6).

### Review fixes (2026-12-31)

An independent review of both stories asked for changes. They were made on the branch `sprint-4-review-fixes`.

| Finding | Fix |
|---|---|
| **4.6:** wing-backs were read as wingers, against Story 4.2 | One shared function, `player_season_role`, for Stories 4.4 and 4.6. All 21 full-back lists changed, 33 of the 71 lists in all; 11 have a new first name |
| **4.5:** loans made permanent counted as new signings and as gaps in the squad | The corrected version above, next to the original |
| **4.5:** some genuine re-signings were read as loan returns | 4 now count (Batshuayi, Tuanzebe, Gündoğan, Begović) |
| **4.6:** 12 players were a year too old; an unclear request or budget passed silently | Ages in completed years; an error when rank and role disagree; a note on a limit under €1,000 |
| **All:** nothing checked the stories against each other | `test_18_cross_story` (13 tests): the same role, age, value and latest move in Stories 4.1 to 4.6, both modules in one session in either order, and the Story 4.4 ranking unchanged. Three deliberate errors were caught |
| **All:** the name check covered two modules | It now covers all 16. It led to two renames in Sprint 3 modules and one duplicate function removed |

**Unchanged:** the raw data, the tables of Stories 4.1 to 4.4, the needs ranking and its weights.

**Full test suite:** 948 tests in 17 notebooks pass (277 from Sprints 1 to 3, then 69, 109, 83, 122, 133 and 142 for Stories 4.1 to 4.6, and 13 across stories).
Added up, all 33 notebooks take about 39 minutes on the development machine (measured with several running at once), against a limit of 90 in CI (raised from 60 on 2026-12-31). GitHub's machines may be
slower. Run the notebooks one after the other: the backtest stops if another one rewrites a table meanwhile.

**Need scores can differ slightly between computers (found in CI on 2026-12-31).** The xG model (Story 3.4) trains on random samples, and the same seed can
draw other samples on another operating system. Its estimates fill gaps in 2025/26, so they reach the need scores. With 20 other seeds, no club's needs or their
order changed and no score moved by more than 0.4 points. Two tests of Story 4.4 compared the scores to one decimal, and failed in the same way when the model was
trained with another seed. They now check the needs and their order exactly, and the scores within 0.5 points.

**Not fixed:**

- A missing stat can still lift a player's score. It is disclosed; changing the score is the product owner's decision.
- 11 of the squad players with too few starts for a role have another role in the shortlist than in Story 4.2, which falls back on the profile.
- `assign_roles` (Story 4.2) fails when no player has 5 starts, very early in a season. Stories 4.4 and 4.6 guard against it.
- The ages in the tables of Sprint 2 and Stories 4.1 and 4.2 are rounded to 2 decimals, so a player a day or two before a birthday can look a year older.

**Open for the product owner**

- Is the ranking good enough to go on with, now that the corrected backtest says it does worse than a simple baseline?
- **Possible new story, not added to the backlog:** let the needs score take the number of starting places into account. It would need other data for a clean test,
  because these eight summers have now been looked at.

**Retrospective**

- *Went well:* fixing the verdict rule before the first comparison left no room to explain the result away. Data copies per worktree kept the
  two stories apart.
- *To improve:* tests per story can't see a name clash between two modules, so a joint check belongs in every parallel build. Also, the original result was close to the line between two verdicts. The size of difference the sample can detect should be worked out while the test is
  designed, not after.

**How to run** (from the repo root, after `15`)

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/16_squad_backtest.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/17_shortlist.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_16_squad_backtest.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_17_shortlist.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_18_cross_story.ipynb
```
