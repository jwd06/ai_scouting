# Feature dictionary — `player_season_features`

Sprints 2 and 3. The Sprint 2 columns are built by `notebooks/06_player_features.ipynb` from the cleaned Transfermarkt tables; the Sprint 3 columns (`fb_*`) are added by `notebooks/11_second_source_features.ipynb` from the FBref-derived tables. 50,799 rows, 206 columns. File: `data/clean/679/player_season_features.parquet` (gitignored).

Every column is computed in Python (`features.ipynb`, `second_source_features.ipynb`). `story` is the story that made it.

**Scopes:** `all` = all club competitions; `league` = domestic league games; `cup` = domestic cup games; `europe` = UEFA club competitions (CL, EL, Conference League, their qualifiers, Super Cup); `other` = other club games: domestic super cups, league play-offs, and competitions with no competitions row.

## 2.1 — Base table

| column | meaning | unit | dtype | missing_pct |
|---|---|---|---|---|
| player_id | Transfermarkt player ID (players.player_id) | ID | int64 | 0.00 |
| season | Season as its start year (2024 = 2024/25; calendar-year leagues: 2024 = the 2025 season) | season start year | int64 | 0.00 |
| player_name | Player name (players.name) | text | str | 0.00 |
| country_of_citizenship | Country of citizenship (players.country_of_citizenship) | text | str | 0.85 |
| foot | Preferred foot (players.foot) | text | str | 1.84 |
| height_in_cm | Height (players.height_in_cm; impossible values emptied in Sprint 1) | cm | float64 | 1.53 |
| apps_all | Appearances in all club competitions this season | games | int64 | 0.00 |
| minutes_all | Minutes played in all club competitions this season | minutes | int64 | 0.00 |
| goals_all | Goals in all club competitions this season | goals | int64 | 0.00 |
| assists_all | Assists in all club competitions this season | assists | int64 | 0.00 |
| yellow_cards_all | Yellow cards in all club competitions this season | cards | int64 | 0.00 |
| red_cards_all | Red cards in all club competitions this season | cards | int64 | 0.00 |
| starts_all | Games started (from game_lineups) in all club competitions this season | games | int64 | 0.00 |
| apps_with_lineup_all | Appearances with a lineup row (denominator of start_rate) in all club competitions this season | games | int64 | 0.00 |
| minutes_unknown_all | Appearances whose minutes are unknown (set to empty in sprint 1) in all club competitions this season | games | int64 | 0.00 |
| apps_league | Appearances in domestic league games this season | games | int64 | 0.00 |
| minutes_league | Minutes played in domestic league games this season | minutes | int64 | 0.00 |
| goals_league | Goals in domestic league games this season | goals | int64 | 0.00 |
| assists_league | Assists in domestic league games this season | assists | int64 | 0.00 |
| yellow_cards_league | Yellow cards in domestic league games this season | cards | int64 | 0.00 |
| red_cards_league | Red cards in domestic league games this season | cards | int64 | 0.00 |
| starts_league | Games started (from game_lineups) in domestic league games this season | games | int64 | 0.00 |
| apps_with_lineup_league | Appearances with a lineup row (denominator of start_rate) in domestic league games this season | games | int64 | 0.00 |
| minutes_unknown_league | Appearances whose minutes are unknown (set to empty in sprint 1) in domestic league games this season | games | int64 | 0.00 |
| apps_cup | Appearances in domestic cup games this season | games | int64 | 0.00 |
| minutes_cup | Minutes played in domestic cup games this season | minutes | int64 | 0.00 |
| goals_cup | Goals in domestic cup games this season | goals | int64 | 0.00 |
| assists_cup | Assists in domestic cup games this season | assists | int64 | 0.00 |
| apps_europe | Appearances in UEFA club competitions (CL, EL, Conference League, their qualifiers, Super Cup) this season | games | int64 | 0.00 |
| minutes_europe | Minutes played in UEFA club competitions (CL, EL, Conference League, their qualifiers, Super Cup) this season | minutes | int64 | 0.00 |
| goals_europe | Goals in UEFA club competitions (CL, EL, Conference League, their qualifiers, Super Cup) this season | goals | int64 | 0.00 |
| assists_europe | Assists in UEFA club competitions (CL, EL, Conference League, their qualifiers, Super Cup) this season | assists | int64 | 0.00 |
| apps_other | Appearances in other club games: domestic super cups, league play-offs, and competitions with no competitions row this season | games | int64 | 0.00 |
| minutes_other | Minutes played in other club games: domestic super cups, league play-offs, and competitions with no competitions row this season | minutes | int64 | 0.00 |
| season_club_id | Club with the most minutes this season (ties: more appearances, then latest game) | ID | Int64 | 2.15 |
| clubs | Every tracked club the player played for this season, most minutes first, as 'id\|id' | IDs | str | 2.15 |
| n_clubs | Number of tracked clubs this season | clubs | int64 | 0.00 |
| league_competition_id | Domestic league with the most league minutes this season (empty: no league games) | ID | str | 9.28 |
| season_club_name | Name of season_club_id (clubs.name) | text | str | 2.15 |

## 2.2 — Per-90 rates

| column | meaning | unit | dtype | missing_pct |
|---|---|---|---|---|
| goal_contributions_all | Goals + assists in all club competitions this season | goals | int64 | 0.00 |
| goal_contributions_league | Goals + assists in domestic league games this season | goals | int64 | 0.00 |
| goals_p90_all | Goals per 90 in all club competitions; empty when minutes is 0 | goals per 90 | float64 | 0.00 |
| assists_p90_all | Assists per 90 in all club competitions; empty when minutes is 0 | assists per 90 | float64 | 0.00 |
| goal_contributions_p90_all | Goals + assists per 90 in all club competitions; empty when minutes is 0 | goals per 90 | float64 | 0.00 |
| yellow_cards_p90_all | Yellow cards per 90 in all club competitions; empty when minutes is 0 | cards per 90 | float64 | 0.00 |
| red_cards_p90_all | Red cards per 90 in all club competitions; empty when minutes is 0 | cards per 90 | float64 | 0.00 |
| goals_p90_league | Goals per 90 in domestic league games; empty when minutes is 0 | goals per 90 | float64 | 9.28 |
| assists_p90_league | Assists per 90 in domestic league games; empty when minutes is 0 | assists per 90 | float64 | 9.28 |
| goal_contributions_p90_league | Goals + assists per 90 in domestic league games; empty when minutes is 0 | goals per 90 | float64 | 9.28 |
| yellow_cards_p90_league | Yellow cards per 90 in domestic league games; empty when minutes is 0 | cards per 90 | float64 | 9.28 |
| red_cards_p90_league | Red cards per 90 in domestic league games; empty when minutes is 0 | cards per 90 | float64 | 9.28 |

## 2.3 — Sample-size protection

| column | meaning | unit | dtype | missing_pct |
|---|---|---|---|---|
| reliable_all | True when minutes_all >= 900 | bool | bool | 0.00 |
| reliable_league | True when minutes_league >= 900; percentiles rank only these rows | bool | bool | 0.00 |
| goals_p90_all_adj | Goals per 90 in all club competitions, shrunk toward the position-group mean (90 x (count + alpha) / (minutes + beta)); empty when minutes is 0 | goals per 90 | float64 | 0.00 |
| assists_p90_all_adj | Assists per 90 in all club competitions, shrunk toward the position-group mean (90 x (count + alpha) / (minutes + beta)); empty when minutes is 0 | assists per 90 | float64 | 0.00 |
| goal_contributions_p90_all_adj | Goals + assists per 90 in all club competitions, shrunk toward the position-group mean (90 x (count + alpha) / (minutes + beta)); empty when minutes is 0 | goals per 90 | float64 | 0.00 |
| yellow_cards_p90_all_adj | Yellow cards per 90 in all club competitions, shrunk toward the position-group mean (90 x (count + alpha) / (minutes + beta)); empty when minutes is 0 | cards per 90 | float64 | 0.00 |
| red_cards_p90_all_adj | Red cards per 90 in all club competitions, shrunk toward the position-group mean (90 x (count + alpha) / (minutes + beta)); empty when minutes is 0 | cards per 90 | float64 | 0.00 |
| goals_p90_league_adj | Goals per 90 in domestic league games, shrunk toward the position-group mean (90 x (count + alpha) / (minutes + beta)); empty when minutes is 0 | goals per 90 | float64 | 9.28 |
| assists_p90_league_adj | Assists per 90 in domestic league games, shrunk toward the position-group mean (90 x (count + alpha) / (minutes + beta)); empty when minutes is 0 | assists per 90 | float64 | 9.28 |
| goal_contributions_p90_league_adj | Goals + assists per 90 in domestic league games, shrunk toward the position-group mean (90 x (count + alpha) / (minutes + beta)); empty when minutes is 0 | goals per 90 | float64 | 9.28 |
| yellow_cards_p90_league_adj | Yellow cards per 90 in domestic league games, shrunk toward the position-group mean (90 x (count + alpha) / (minutes + beta)); empty when minutes is 0 | cards per 90 | float64 | 9.28 |
| red_cards_p90_league_adj | Red cards per 90 in domestic league games, shrunk toward the position-group mean (90 x (count + alpha) / (minutes + beta)); empty when minutes is 0 | cards per 90 | float64 | 9.28 |

## 2.4 — Age and experience

| column | meaning | unit | dtype | missing_pct |
|---|---|---|---|---|
| date_of_birth | Date of birth (players.date_of_birth) | date | datetime64[us] | 0.01 |
| apps_national | National-team appearances this season (tournament games in the dataset only) | games | int64 | 0.00 |
| minutes_national | National-team minutes this season (tournament games in the dataset only) | minutes | int64 | 0.00 |
| career_apps | Club appearances from the first season in the data up to and including this season | games | int64 | 0.00 |
| career_minutes | Club minutes up to and including this season | minutes | int64 | 0.00 |
| career_league_minutes | Domestic league minutes up to and including this season | minutes | int64 | 0.00 |
| career_europe_minutes | UEFA club competition minutes up to and including this season | minutes | int64 | 0.00 |
| career_national_minutes | National-team tournament minutes up to and including this season | minutes | int64 | 0.00 |
| career_seasons | Seasons with at least one club minute, up to and including this season | seasons | int64 | 0.00 |
| first_season_in_data | First season the player has an appearance in the data | season start year | int64 | 0.00 |
| career_from_first_season | True when first_season_in_data is the data's first season (2012): the career may be longer than counted | bool | bool | 0.00 |
| season_start_date | First game of the main league's season; with no league games, the player's first game of the season | date | datetime64[us] | 0.00 |
| international_caps_now | International caps as of the scrape (players.international_caps). NOT per season: don't use for past seasons in a model | caps | float64 | 35.13 |
| age_season_start | Age on season_start_date | years | float64 | 0.01 |
| age_at_reference | Age on the dataset's reference date (latest match, 2026-07-06) | years | float64 | 0.01 |

## 2.5 — Position

| column | meaning | unit | dtype | missing_pct |
|---|---|---|---|---|
| lineup_position | Lineup position used most this season (starts first) | text | str | 0.06 |
| lineup_position_group | Group of lineup_position (Goalkeeper, Defender, Midfield, Attack) | text | str | 0.06 |
| position_group | Position group from the player profile (players.position); lineup group when the profile has none | text | str | 0.00 |
| position_source | Where position_group comes from: 'profile' or 'lineup' | text | str | 0.00 |
| role | Detailed position from the player profile (players.sub_position), e.g. Centre-Forward | text | str | 0.04 |
| position_mismatch | True when the profile group and this season's lineup group are both known and differ | bool | bool | 0.00 |
| goals_p90_league_adj_pct | Percentile of goals_p90_league_adj within position group and season (all leagues), among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| goals_p90_league_adj_pct_league | Percentile of goals_p90_league_adj within position group, season and main league, among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| assists_p90_league_adj_pct | Percentile of assists_p90_league_adj within position group and season (all leagues), among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| assists_p90_league_adj_pct_league | Percentile of assists_p90_league_adj within position group, season and main league, among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| goal_contributions_p90_league_adj_pct | Percentile of goal_contributions_p90_league_adj within position group and season (all leagues), among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| goal_contributions_p90_league_adj_pct_league | Percentile of goal_contributions_p90_league_adj within position group, season and main league, among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| onpitch_gf_p90_pct | Percentile of onpitch_gf_p90 within position group and season (all leagues), among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| onpitch_gf_p90_pct_league | Percentile of onpitch_gf_p90 within position group, season and main league, among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| onpitch_ga_p90_pct | Percentile of onpitch_ga_p90 within position group and season (all leagues), among reliable_league rows (100 = best). Reversed, so 100 = fewest conceded. | percentile 0-100 | float64 | 49.70 |
| onpitch_ga_p90_pct_league | Percentile of onpitch_ga_p90 within position group, season and main league, among reliable_league rows (100 = best). Reversed, so 100 = fewest conceded. | percentile 0-100 | float64 | 49.70 |
| onpitch_gd_p90_pct | Percentile of onpitch_gd_p90 within position group and season (all leagues), among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| onpitch_gd_p90_pct_league | Percentile of onpitch_gd_p90 within position group, season and main league, among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| minutes_share_pct | Percentile of minutes_share within position group and season (all leagues), among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |
| minutes_share_pct_league | Percentile of minutes_share within position group, season and main league, among reliable_league rows (100 = best). | percentile 0-100 | float64 | 49.70 |

## 2.6 — Contribution and team context

| column | meaning | unit | dtype | missing_pct |
|---|---|---|---|---|
| league_minutes_at_season_club | League minutes for season_club_id | minutes | int64 | 0.00 |
| club_league_id | League of the season club in the computed league table | ID | str | 3.65 |
| club_league_games | League games the season club played this season | games | float64 | 3.65 |
| club_ppg | Season club's league points per game (3 for a win, 1 for a draw) | points per game | float64 | 3.65 |
| club_gd_per_game | Season club's league goal difference per game | goals per game | float64 | 3.65 |
| club_league_rank | Season club's rank in the computed league table (points, goal difference, goals scored) | rank | float64 | 3.65 |
| club_league_size | Clubs in that league table | clubs | float64 | 3.65 |
| start_rate_all | starts_all / apps_with_lineup_all | share 0-1 | float64 | 0.06 |
| start_rate_league | starts_league / apps_with_lineup_league | share 0-1 | float64 | 9.29 |
| minutes_share | league_minutes_at_season_club / (club_league_games x 90) | share 0-1 | float64 | 3.65 |
| onpitch_apps | League appearances used for the on-pitch goals (complete games, known on-minute) | games | int64 | 0.00 |
| onpitch_minutes | Minutes of those appearances | minutes | int64 | 0.00 |
| onpitch_gf | Team league goals scored while the player was on the pitch | goals | int64 | 0.00 |
| onpitch_ga | Team league goals conceded while the player was on the pitch | goals | int64 | 0.00 |
| onpitch_gf_p90 | onpitch_gf per 90 onpitch_minutes | goals per 90 | float64 | 9.29 |
| onpitch_ga_p90 | onpitch_ga per 90 onpitch_minutes (lower is better) | goals per 90 | float64 | 9.29 |
| onpitch_gd_p90 | onpitch_gf_p90 - onpitch_ga_p90: on-pitch goal difference per 90 | goals per 90 | float64 | 9.29 |

## 3.3 — FBref match and coverage

- Accepted FBref rows (Story 3.3) summed per player-season: 18,589 player-seasons have FBref stats.
- 134 matched FBref player-seasons (60,489 minutes) have no row here, because Transfermarkt has no appearance for the player that season (see `docs/sprints/sprint-3.md`).
- Rates use the minutes of their stat group: `fb_minutes` (basic stats, xG), `fb_adv_minutes` (advanced stats; first half of 2025/26 only), `fb_xag_minutes` (xAG). Priors: `docs/shrinkage_priors_second_source.csv`.

| column | meaning | unit | dtype | missing_pct |
|---|---|---|---|---|
| fb_rows | FBref rows (one per club and big-5 league) matched to this player-season (Story 3.3, accepted matches only) | rows | float64 | 63.41 |
| fb_teams | FBref clubs of those rows, most minutes first, as 'club\|club' | text | string | 63.41 |
| fb_leagues | Big-5 leagues of those rows, as 'GB1\|ES1' | text | string | 63.41 |
| fb_match_confidence | Lowest match confidence of those rows (Story 3.3; 1 = name, birth year, minutes and club all agree) | score 0-1 | float64 | 63.41 |
| fb_match_review | True when a row was accepted with medium confidence and is on docs/player_match_review.csv | bool | boolean | 63.41 |
| fb_minutes | FBref league minutes in the matched rows (big-5 leagues only) | minutes | float64 | 63.41 |
| fb_minutes_share | fb_minutes / minutes_league: share of the Transfermarkt league minutes the FBref stats cover (above 1 where Transfermarkt is missing appearances) | share | float64 | 63.41 |

## 3.4 — Expected goals (provider or estimate)

| column | meaning | unit | dtype | missing_pct |
|---|---|---|---|---|
| fb_xg_source | Where fb_xg comes from: 'fbref_opta', 'understat' (2025/26), 'estimate' (Story 3.4), or several joined with '\|' | text | str | 63.41 |
| fb_np_goals | Non-penalty goals in the matched FBref rows | goals | float64 | 63.41 |
| fb_np_goals_minus_npxg | fb_np_goals - fb_npxg: finishing above (+) or below (-) the chances | goals | float64 | 63.41 |
| fb_xg | Expected goals, penalties included: provider xG, or the Story 3.4 estimate where there is none (fb_xg_source): total in the matched FBref rows | xG | float64 | 63.41 |
| fb_xg_p90 | Expected goals, penalties included: provider xG, or the Story 3.4 estimate where there is none (fb_xg_source), per 90 of FBref league minutes (fb_minutes); empty when those minutes are 0 | xG per 90 | float64 | 63.41 |
| fb_xg_p90_adj | Expected goals, penalties included: provider xG, or the Story 3.4 estimate where there is none (fb_xg_source), per 90 of FBref league minutes (fb_minutes), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | xG per 90 | float64 | 63.41 |
| fb_xg_p90_adj_pct | Percentile of fb_xg_p90_adj within position group and season, among fb_reliable rows (100 = most) | percentile 0-100 | float64 | 77.91 |
| fb_npxg | Non-penalty expected goals: provider npxG, or the Story 3.4 estimate (fb_xg_source): total in the matched FBref rows | xG | float64 | 63.41 |
| fb_npxg_p90 | Non-penalty expected goals: provider npxG, or the Story 3.4 estimate (fb_xg_source), per 90 of FBref league minutes (fb_minutes); empty when those minutes are 0 | xG per 90 | float64 | 63.41 |
| fb_npxg_p90_adj | Non-penalty expected goals: provider npxG, or the Story 3.4 estimate (fb_xg_source), per 90 of FBref league minutes (fb_minutes), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | xG per 90 | float64 | 63.41 |
| fb_npxg_p90_adj_pct | Percentile of fb_npxg_p90_adj within position group and season, among fb_reliable rows (100 = most) | percentile 0-100 | float64 | 77.91 |

## 3.5 — Shooting, passing, defending and the pressing stand-in

**Pressing.** No source in scope has pressure counts after 2021/22 (Story 3.1). `fb_pressing_standin_*` is **defensive activity, a stand-in for pressing** (decision D3): tackles won + interceptions + fouls committed, the combination that exists in every season. The `validation` column gives each defending feature's Spearman ρ with real pressures in 2021/22, per position group. Use it as an indicator, not as a pressure count.

| column | meaning | unit | dtype | missing_pct | validation |
|---|---|---|---|---|---|
| fb_reliable | True when fb_minutes >= 900; the fb_minutes percentiles rank only these rows | bool | bool | 0.00 |  |
| fb_adv_minutes | Minutes the advanced stats cover: = fb_minutes up to 2024/25; the first half of 2025/26 (v25) in 2025/26 | minutes | float64 | 63.41 |  |
| fb_adv_reliable | True when fb_adv_minutes >= 900; the advanced-stat percentiles rank only these rows | bool | bool | 0.00 |  |
| fb_adv_coverage | 'full', 'partial' (2025/26 first half) or 'none': how much of the season the advanced stats cover | text | string | 63.41 |  |
| fb_xag_minutes | Minutes of the rows that have an xAG value (in 2025/26, only rows that agree with FBref have Understat xA) | minutes | float64 | 63.41 |  |
| fb_xag_source | Where fb_xag comes from: 'fbref_opta' or 'understat', or several joined with '\|' | text | string | 63.98 |  |
| fb_shots | Shots, penalties excluded: total in the matched FBref rows | shots | float64 | 63.41 |  |
| fb_shots_p90 | Shots, penalties excluded, per 90 of FBref league minutes (fb_minutes); empty when those minutes are 0 | shots per 90 | float64 | 63.41 |  |
| fb_shots_p90_adj | Shots, penalties excluded, per 90 of FBref league minutes (fb_minutes), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | shots per 90 | float64 | 63.41 |  |
| fb_shots_p90_adj_pct | Percentile of fb_shots_p90_adj within position group and season, among fb_reliable rows (100 = most) | percentile 0-100 | float64 | 77.91 |  |
| fb_shots_on_target | Shots on target, penalties excluded: total in the matched FBref rows | shots | float64 | 63.41 |  |
| fb_shots_on_target_p90 | Shots on target, penalties excluded, per 90 of FBref league minutes (fb_minutes); empty when those minutes are 0 | shots per 90 | float64 | 63.41 |  |
| fb_shots_on_target_p90_adj | Shots on target, penalties excluded, per 90 of FBref league minutes (fb_minutes), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | shots per 90 | float64 | 63.41 |  |
| fb_shots_on_target_p90_adj_pct | Percentile of fb_shots_on_target_p90_adj within position group and season, among fb_reliable rows (100 = most) | percentile 0-100 | float64 | 77.91 |  |
| fb_xag | Expected assisted goals: xG of the shots after the player's passes (FBref xAG; Understat xA in 2025/26): total in the matched FBref rows | xG | float64 | 63.98 |  |
| fb_xag_p90 | Expected assisted goals: xG of the shots after the player's passes (FBref xAG; Understat xA in 2025/26), per 90 of the minutes with an xAG value (fb_xag_minutes); empty when those minutes are 0 | xG per 90 | float64 | 63.98 |  |
| fb_xag_p90_adj | Expected assisted goals: xG of the shots after the player's passes (FBref xAG; Understat xA in 2025/26), per 90 of the minutes with an xAG value (fb_xag_minutes), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | xG per 90 | float64 | 63.98 |  |
| fb_xag_p90_adj_pct | Percentile of fb_xag_p90_adj within position group and season, among fb_xag_minutes >= 900 rows (100 = most) | percentile 0-100 | float64 | 78.10 |  |
| fb_tackles_won | Tackles won: total in the matched FBref rows | tackles | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.67, Attack 0.59, Midfield 0.54 |
| fb_tackles_won_p90 | Tackles won, per 90 of FBref league minutes (fb_minutes); empty when those minutes are 0 | tackles per 90 | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.67, Attack 0.59, Midfield 0.54 |
| fb_tackles_won_p90_adj | Tackles won, per 90 of FBref league minutes (fb_minutes), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | tackles per 90 | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.67, Attack 0.59, Midfield 0.54 |
| fb_tackles_won_p90_adj_pct | Percentile of fb_tackles_won_p90_adj within position group and season, among fb_reliable rows (100 = most) | percentile 0-100 | float64 | 77.91 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.67, Attack 0.59, Midfield 0.54 |
| fb_interceptions | Interceptions: total in the matched FBref rows | interceptions | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.16, Attack 0.32, Midfield 0.17 |
| fb_interceptions_p90 | Interceptions, per 90 of FBref league minutes (fb_minutes); empty when those minutes are 0 | interceptions per 90 | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.16, Attack 0.32, Midfield 0.17 |
| fb_interceptions_p90_adj | Interceptions, per 90 of FBref league minutes (fb_minutes), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | interceptions per 90 | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.16, Attack 0.32, Midfield 0.17 |
| fb_interceptions_p90_adj_pct | Percentile of fb_interceptions_p90_adj within position group and season, among fb_reliable rows (100 = most) | percentile 0-100 | float64 | 77.91 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.16, Attack 0.32, Midfield 0.17 |
| fb_fouls | Fouls committed: total in the matched FBref rows | fouls | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.47, Attack 0.44, Midfield 0.41 |
| fb_fouls_p90 | Fouls committed, per 90 of FBref league minutes (fb_minutes); empty when those minutes are 0 | fouls per 90 | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.47, Attack 0.44, Midfield 0.41 |
| fb_fouls_p90_adj | Fouls committed, per 90 of FBref league minutes (fb_minutes), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | fouls per 90 | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.47, Attack 0.44, Midfield 0.41 |
| fb_pressing_standin | Defensive activity, a stand-in for pressing: tackles won + interceptions + fouls committed (decision D3). NOT a pressure count: total in the matched FBref rows | actions | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.56, Attack 0.62, Midfield 0.49 |
| fb_pressing_standin_p90 | Defensive activity, a stand-in for pressing: tackles won + interceptions + fouls committed (decision D3). NOT a pressure count, per 90 of FBref league minutes (fb_minutes); empty when those minutes are 0 | actions per 90 | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.56, Attack 0.62, Midfield 0.49 |
| fb_pressing_standin_p90_adj | Defensive activity, a stand-in for pressing: tackles won + interceptions + fouls committed (decision D3). NOT a pressure count, per 90 of FBref league minutes (fb_minutes), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | actions per 90 | float64 | 63.41 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.56, Attack 0.62, Midfield 0.49 |
| fb_pressing_standin_p90_adj_pct | Percentile of fb_pressing_standin_p90_adj within position group and season, among fb_reliable rows (100 = most) | percentile 0-100 | float64 | 77.91 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.56, Attack 0.62, Midfield 0.49 |
| fb_tackles | Tackles attempted: total in the matched FBref rows | tackles | float64 | 64.03 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.75, Attack 0.59, Midfield 0.58 |
| fb_tackles_p90 | Tackles attempted, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only); empty when those minutes are 0 | tackles per 90 | float64 | 64.03 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.75, Attack 0.59, Midfield 0.58 |
| fb_tackles_p90_adj | Tackles attempted, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | tackles per 90 | float64 | 64.03 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.75, Attack 0.59, Midfield 0.58 |
| fb_tackles_p90_adj_pct | Percentile of fb_tackles_p90_adj within position group and season, among fb_adv_reliable rows (100 = most) | percentile 0-100 | float64 | 79.23 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.75, Attack 0.59, Midfield 0.58 |
| fb_tackles_att_3rd | Tackles in the attacking third: total in the matched FBref rows | tackles | float64 | 64.03 | Spearman ρ with pressures att 3rd per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.77, Attack 0.22, Midfield 0.48 |
| fb_tackles_att_3rd_p90 | Tackles in the attacking third, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only); empty when those minutes are 0 | tackles per 90 | float64 | 64.03 | Spearman ρ with pressures att 3rd per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.77, Attack 0.22, Midfield 0.48 |
| fb_tackles_att_3rd_p90_adj | Tackles in the attacking third, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | tackles per 90 | float64 | 64.03 | Spearman ρ with pressures att 3rd per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.77, Attack 0.22, Midfield 0.48 |
| fb_tackles_att_3rd_p90_adj_pct | Percentile of fb_tackles_att_3rd_p90_adj within position group and season, among fb_adv_reliable rows (100 = most) | percentile 0-100 | float64 | 79.23 | Spearman ρ with pressures att 3rd per 90 (vivovinco 2021/22, ≥ 900 min): Defender 0.77, Attack 0.22, Midfield 0.48 |
| fb_recoveries | Ball recoveries: total in the matched FBref rows | recoveries | float64 | 64.03 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender -0.13, Attack 0.35, Midfield 0.14 |
| fb_recoveries_p90 | Ball recoveries, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only); empty when those minutes are 0 | recoveries per 90 | float64 | 64.03 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender -0.13, Attack 0.35, Midfield 0.14 |
| fb_recoveries_p90_adj | Ball recoveries, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | recoveries per 90 | float64 | 64.03 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender -0.13, Attack 0.35, Midfield 0.14 |
| fb_recoveries_p90_adj_pct | Percentile of fb_recoveries_p90_adj within position group and season, among fb_adv_reliable rows (100 = most) | percentile 0-100 | float64 | 79.23 | Spearman ρ with pressures per 90 (vivovinco 2021/22, ≥ 900 min): Defender -0.13, Attack 0.35, Midfield 0.14 |
| fb_blocks | Blocks (shots and passes): total in the matched FBref rows | blocks | float64 | 64.03 |  |
| fb_blocks_p90 | Blocks (shots and passes), per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only); empty when those minutes are 0 | blocks per 90 | float64 | 64.03 |  |
| fb_blocks_p90_adj | Blocks (shots and passes), per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | blocks per 90 | float64 | 64.03 |  |
| fb_blocks_p90_adj_pct | Percentile of fb_blocks_p90_adj within position group and season, among fb_adv_reliable rows (100 = most) | percentile 0-100 | float64 | 79.23 |  |
| fb_clearances | Clearances: total in the matched FBref rows | clearances | float64 | 64.03 |  |
| fb_clearances_p90 | Clearances, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only); empty when those minutes are 0 | clearances per 90 | float64 | 64.03 |  |
| fb_clearances_p90_adj | Clearances, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | clearances per 90 | float64 | 64.03 |  |
| fb_clearances_p90_adj_pct | Percentile of fb_clearances_p90_adj within position group and season, among fb_adv_reliable rows (100 = most) | percentile 0-100 | float64 | 79.23 |  |
| fb_aerials_won | Aerial duels won: total in the matched FBref rows | duels | float64 | 64.03 |  |
| fb_aerials_won_p90 | Aerial duels won, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only); empty when those minutes are 0 | duels per 90 | float64 | 64.03 |  |
| fb_aerials_won_p90_adj | Aerial duels won, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | duels per 90 | float64 | 64.03 |  |
| fb_aerials_won_p90_adj_pct | Percentile of fb_aerials_won_p90_adj within position group and season, among fb_adv_reliable rows (100 = most) | percentile 0-100 | float64 | 79.23 |  |
| fb_key_passes | Key passes (passes that lead directly to a shot): total in the matched FBref rows | passes | float64 | 64.03 |  |
| fb_key_passes_p90 | Key passes (passes that lead directly to a shot), per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only); empty when those minutes are 0 | passes per 90 | float64 | 64.03 |  |
| fb_key_passes_p90_adj | Key passes (passes that lead directly to a shot), per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | passes per 90 | float64 | 64.03 |  |
| fb_key_passes_p90_adj_pct | Percentile of fb_key_passes_p90_adj within position group and season, among fb_adv_reliable rows (100 = most) | percentile 0-100 | float64 | 79.23 |  |
| fb_prog_passes | Progressive passes: total in the matched FBref rows | passes | float64 | 64.03 |  |
| fb_prog_passes_p90 | Progressive passes, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only); empty when those minutes are 0 | passes per 90 | float64 | 64.03 |  |
| fb_prog_passes_p90_adj | Progressive passes, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | passes per 90 | float64 | 64.03 |  |
| fb_prog_passes_p90_adj_pct | Percentile of fb_prog_passes_p90_adj within position group and season, among fb_adv_reliable rows (100 = most) | percentile 0-100 | float64 | 79.23 |  |
| fb_prog_carries | Progressive carries: total in the matched FBref rows | carries | float64 | 64.03 |  |
| fb_prog_carries_p90 | Progressive carries, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only); empty when those minutes are 0 | carries per 90 | float64 | 64.03 |  |
| fb_prog_carries_p90_adj | Progressive carries, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | carries per 90 | float64 | 64.03 |  |
| fb_prog_carries_p90_adj_pct | Percentile of fb_prog_carries_p90_adj within position group and season, among fb_adv_reliable rows (100 = most) | percentile 0-100 | float64 | 79.23 |  |
| fb_sca | Shot-creating actions: total in the matched FBref rows | actions | float64 | 64.03 |  |
| fb_sca_p90 | Shot-creating actions, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only); empty when those minutes are 0 | actions per 90 | float64 | 64.03 |  |
| fb_sca_p90_adj | Shot-creating actions, per 90 of the minutes the advanced stats cover (fb_adv_minutes; the first half of 2025/26 only), shrunk toward the position-group mean (Story 2.3 method); empty when those minutes are 0 | actions per 90 | float64 | 64.03 |  |
| fb_sca_p90_adj_pct | Percentile of fb_sca_p90_adj within position group and season, among fb_adv_reliable rows (100 = most) | percentile 0-100 | float64 | 79.23 |  |
