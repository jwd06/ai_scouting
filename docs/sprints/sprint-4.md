# Sprint 4 — Club squad needs analysis

**Status:** Stories 4.1 and 4.2 are done and waiting for the product owner's review. Stories 4.3 to 4.6 are not started (scope
set by the product owner, 2026-12-26).

**Sprint goal:** given a Premier League club, the system returns its top 3 to 5 recruitment needs, each with a type, a score
calculated in Python and the evidence behind it.

| # | Story | Priority | Status |
|---|---|---|---|
| 4.1 | Squad snapshot | Must | Done (2026-12-26), waiting for review |
| 4.2 | Depth, dependency and succession | Must | Done (2026-12-26, revised 2026-12-28 after an independent review), waiting for the sprint review |
| 4.3 to 4.6 | Quality against peers, ranked needs, backtest, thin shortlist | Must / Should | Not started |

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
