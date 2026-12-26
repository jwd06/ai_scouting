# Second data source: comparison and recommendation

Sprint 3 · Story 3.1 (spike). The probes ran on 2026-12-25 between 02:42 and 02:44 UTC (the evening of 2026-12-24, local
time). The terms of use were read by hand on 2026-12-24.

The facts below come from `notebooks/07_second_source_spike.ipynb`. Its raw results are in `docs/second_source_evidence.csv`
(363 rows, one per probe) and its tables are in `docs/second_source_evidence.md`. Terms of use come from the pages cited.

**Product owner's scope (2026-12-24):**
- Sources in scope: free and open data, and Kaggle datasets (loaded with KaggleHub).
- Leagues: the big 5 (GB1, ES1, L1, IT1, FR1), seasons 2019/20 to 2025/26. Brentford 2025/26 must be covered.
- Out of scope: API tiers that need a key, and paid APIs.

## Summary

- **The best sources in scope are FBref season tables on Kaggle.** Between them they cover every big-5 season from
  2017/18 to now:
  - `emrey3lmaz` (CC0, 2017/18 to 2024/25): xG, xA, shots, passing, progressive actions, tackles by third, interceptions,
    recoveries and fouls, in every season.
  - `hubertsidorowicz` (2024/25 onwards): the same stats for 2024/25 and for the first half of 2025/26, and basic stats
    after that.
  - `akshankrithick` (2017/18 to 2023/24) is a narrower copy of the same FBref data. It has no xA, no tackles by third
    and no recoveries, so it is now only a cross-check.
- **Their totals match Transfermarkt.** Goals and minutes per league-season are within ±1.7% in 88 of 90 comparisons.
  The two exceptions are both La Liga 2020/21, where the gap is on the Transfermarkt side.
- **Full-season 2025/26 xG and xA exist, but only as a join.** FBref deleted its Opta advanced data on 2026-01-20, so
  `hubertsidorowicz` has advanced stats only up to about 21 matches (v25). `chuongtrinh` 2025/26 adds Understat (xG,
  xA, xGChain, xGBuildup) and SofaScore (xG, xA, tackles, recoveries, possession won in the attacking third) season stats
  to FBref's basic rows.
  - The uploader joined them by player name only. Players listed for two clubs in one league get their whole-season
    totals on both rows, and some players who changed league get the wrong totals. As uploaded, Understat's goals run
    2.0 to 10.1% above FBref's, depending on the league.
  - Checked row by row, 83 to 88% of rows agree with FBref on goals and minutes for Understat, and 87 to 92% for
    SofaScore. On those rows the two providers' xG agree closely (Spearman 0.982 for players with at least 900 minutes).
  - Brentford 2025/26: 26 of 26 rows are consistent for Understat, and 25 of 26 for SofaScore.
- **No source in scope has pressure counts after 2021/22.** One Kaggle table from 2021/22 still has StatsBomb pressures.
  On that season, the stats that still exist track pressing moderately well: Spearman ρ 0.49 to 0.75, depending on the
  stat and position. Thanks to `emrey3lmaz`, attacking-third tackles (ρ 0.77 with attacking-third pressures for
  defenders) now exist in every season to 2024/25. So "presses well" can be scored only with a stand-in that is
  validated and labelled as one.
- **No source in scope has shot-level data for the seasons we score.** StatsBomb's only complete big-5 seasons are from
  2015/16 (1,517 matches), and the Wyscout public data is from 2017/18. Story 3.4 needs a decision (see below).
- **Our own data has a gap.** Transfermarkt's La Liga 2020/21 appearances are missing goals and minutes in 100 of the
  380 games. Against FBref, about 61 goals and 34,482 minutes (4.8%) are missing.

## Comparison

| Candidate | Stats it has | Big-5 coverage | Shot-level | Terms and licence | Access | Player IDs for matching | Verdict |
|---|---|---|---|---|---|---|---|
| **FBref tables on Kaggle: emrey3lmaz** (v1, 2017/18 to 2024/25) | xG, npxG, xAG, xA, shots, passing (by length, key passes, final third), progressive passes, carries and receptions, SCA/GCA, tackles by third, challenges, interceptions, blocks, clearances, recoveries, fouls, aerials, touches by zone, on-pitch +/- and xG +/- | All 5 leagues, every season from 2017/18 to 2024/25 | No | CC0, the uploader's label. Scraped from FBref; the column names follow the `soccerdata` package (see the provenance risk) | `kagglehub`, no login | Name, nation, club, league, position, birth **year** | **Recommended (history)** |
| **FBref tables on Kaggle: hubertsidorowicz** (2024/25 v43, 2025/26 v25 and v36, 2026/27 v17) | 2024/25 and 2025/26 v25: xG, npxG, xAG, xA, shots, passing, progressive passes and carries, SCA/GCA, tackles by third, interceptions, blocks, recoveries, aerials, touches. 2025/26 v36 and 2026/27: shots, SoT, tackles won, interceptions, fouls, crosses, offsides, on-pitch +/- | All 5 leagues. 2024/25 full; 2025/26 advanced for about half the season, basic for all of it; 2026/27 in progress, updated weekly (last on 2026-12-23) | No | MIT, the uploader's label. Scraped from FBref | `kagglehub`, pinned versions, no login | Name, nation, club, league, position, birth year | **Recommended (primary from 2024/25)** |
| **chuongtrinh 2025/26** (v3) | FBref basic stats, plus Understat season stats (xG, npxG, xA, xGChain, xGBuildup, shots, key passes) and SofaScore season stats (xG, xA, tackles, interceptions, recoveries, possession won in the attacking third, duels, passes, touches, rating) joined by name | All 5 leagues, full 2025/26 (2,839 rows, the same as `hubertsidorowicz` v36) | No | MIT, the uploader's label. Its description names FBref, Understat and SofaScore. Understat has no terms page we could find, and SofaScore's terms page can't be read by the probe | `kagglehub`, no login | Name, nation, club, league, position, birth year; SofaScore player and team IDs | **Recommended with conditions:** only for 2025/26 xG and xA, and only on rows that agree with FBref (section below) |
| **FBref tables on Kaggle: akshankrithick** (v2, 2017/18 to 2023/24) | xG, npxG, shots, passing (completion by length, key passes, final third), progressive passes and carries, tackles, interceptions, blocks, clearances, take-ons, aerial %, SCA/GCA per 90. **No xA, no tackles by third, no recoveries.** | All 5 leagues, every season | No | MIT, the uploader's label. Scraped from FBref | `kagglehub`, no login | Name, nation, club, league, position, birth year | Cross-check only: `emrey3lmaz` has the same seasons with more stats |
| **FBref 2021/22 on Kaggle: vivovinco** (v3, scraped May 2022) | Everything FBref had before its move to Opta, **including StatsBomb pressures** (by third, and successful). No xG. Values are per 90 | All 5 leagues, 2021/22 only | No | CC BY 4.0, the uploader's label. Scraped from FBref | `kagglehub`, no login | Name, nation, club, birth year | **Recommended (to validate the pressing stand-in only)** |
| **FBref 2022/23 on Kaggle: vivovinco 2022/23** (v5, 2023-02-12) | Opta-era FBref stats: shots, passing, progressive passes, tackles by third, interceptions, recoveries. No pressures | All 5 leagues, but only up to 23 matches: scraped mid-season | No | CC BY 4.0, the uploader's label. Scraped from FBref | `kagglehub`, no login | Name, nation, club, birth year | Not recommended: half a season, and `emrey3lmaz` has the full one |
| **kenmutisya xG sample** (v1, 2025/26) | Player xG, xA, xGOT, shots and chances per 90, rating | All 5 leagues, 1,985 players with at least 450 minutes | No | "Other (specified in description)". All 1,985 rows link to fotmob.com (scraped 2026-11-24), and FotMob's terms forbid scraping and redistribution (see FotMob) | `kagglehub`, no login | FotMob IDs | Rejected: a FotMob scrape, which FotMob's terms forbid |
| **StatsBomb open data** | Full event data: shots with location, body part, freeze frames and StatsBomb xG; passes; pressures; 360 data for some matches | Complete seasons: PL, La Liga, Serie A and Ligue 1 in 2015/16 (1,517 matches). Since 2019 only partial releases, mostly one club's matches: La Liga 2019/20 and 2020/21, Ligue 1 2021/22 and 2022/23, Bundesliga 2023/24. All but La Liga 2019/20 have 360 data | **Yes** | Research use only; no commercial use; **no redistribution**; credit StatsBomb with its logo; asks users to register ([User Agreement, 2023-09-08](https://github.com/statsbomb/open-data/blob/master/LICENSE.pdf)) | GitHub raw JSON (robots.txt 404, files 200) | StatsBomb player IDs and names; no birth dates | Partial: only for Story 3.4 if a shot-level model is kept |
| **Wyscout public dataset** (Pappalardo et al., 2019) | Event data (passes, duels, shots with tags and positions), plus players, teams and matches files | 2017/18, all 5 leagues, plus World Cup 2018 and Euro 2016 | Yes (shots with x/y) | CC BY 4.0 per the Kaggle mirror (`aleespinosa/soccer-match-event-dataset`). The figshare API gives no licence | figshare API (200), or Kaggle mirror (3.2 GB) | Wyscout IDs (players file) | Partial: an alternative to StatsBomb for Story 3.4 |
| **EA SPORTS FC 26 ratings** (Kaggle `rovnez` v3, CC BY 4.0; `justdhia` v1, CC0) | Game ratings, not measured stats: stamina, aggression, interceptions, defensive awareness, tackling. `rovnez`: `work_rate` is **0% filled**. `justdhia`: no work-rate column at all, play styles 45% filled | `rovnez`: 3,204 big-5 players, ratings dated 2025-09-19. `justdhia`: 16,228 players, league names with sponsors | No | The uploaders' labels (`rovnez` scraped SoFIFA) | `kagglehub` | Full birth date | Not recommended: ratings are EA's opinion, not data, and neither has a work rate |
| **sananmuzaffarov injuries** (v2, CC BY-SA 4.0) | Injury records: type, days out, games missed, dates, player, club | All 5 leagues, 2020/21 to 2024/25 (15,603 rows). No 2025/26 | No | CC BY-SA 4.0, the uploader's label. The description names no source | `kagglehub` | Player name and club only | Out of scope for 3.1 (not performance stats). Could feed availability in the performance projection later |
| **FBref directly** | Basic stats only since 2026-01-20: "The advanced data has been deleted and cannot be provided" ([Sports Reference, 2026-01-20](https://www.sports-reference.com/blog/2026/01/fbref-stathead-data-update/)) | All 5 leagues | No | Terms 5.9 forbid "any automated means to access or use the Site" without written permission, and 5.10 forbid building a competing database ([Terms of Use](https://www.sports-reference.com/termsofuse.html)). Bot limit: 10 requests a minute ([bot-traffic page](https://www.sports-reference.com/bot-traffic.html)) | **403** for robots.txt and pages (Cloudflare) | FBref player ID | Rejected: automated access is forbidden and blocked |
| **Understat** | xG, xA, shots (shot-level) | Big 5 + RPL | Yes | No terms page found | **200, but a maintenance page** ("We will come back soon"); robots.txt has no rules | Understat IDs | Rejected: down |
| **statz.ai** | Unknown | Unknown | Unknown | Terms page answers 403 | robots.txt **disallows** `/api/`, so the API was not requested | — | Rejected: robots.txt disallows the API |
| **SofaScore** (unofficial API) | Tackles, interceptions, duels, ratings | Many leagues | Partly | Terms page not readable by the probe | API **403**, robots.txt 403 | SofaScore IDs | Rejected: blocked |
| **FotMob** (unofficial API) | Opta xG, shot maps, defensive stats | Many leagues | Yes | "scraping, reproduction, redistribution … without the express written consent of FotMob is strictly prohibited"; "automatic services (robots, spiders, etc.) … forbidden" ([tos.txt](https://www.fotmob.com/tos.txt), 2026-10-22) | robots.txt **disallows** `/api/*` for every agent except a few search engines, so the API was not requested | FotMob IDs | Rejected: robots.txt and the terms forbid it |
| **WhoScored** | Opta event-derived stats | Big 5 + others | Partly | Terms page answers 403 | Pages **403** (Cloudflare). One run that was later discarded got a 200, so the block isn't constant | WhoScored IDs | Rejected: blocked, and the terms can't be read |
| **API-Football, Sportmonks, Opta / Stats Perform, Wyscout / Hudl, StatsBomb (paid)** | — | — | — | — | — | — | Out of scope: product owner's decision (key or payment needed) |

### Coverage of the recommended set (big 5)

From `docs/second_source_evidence.md`. The labels:
- **yes:** the whole season, from a table whose totals match Transfermarkt.
- **joined:** only from `chuongtrinh`'s Understat or SofaScore columns, usable on the rows that agree with FBref.
- **half:** only the first part of the season (`hubertsidorowicz` v25, up to about 21 matches).

| Season | Sources | xG | xA | Shots | Progressive passes | Tackles and interceptions | Pressures | Attacking-third tackles | Recoveries | Possession won in attacking third |
|---|---|---|---|---|---|---|---|---|---|---|
| 2019/20 | emrey3lmaz, akshankrithick | yes | yes | yes | yes | yes | – | yes | yes | – |
| 2020/21 | emrey3lmaz, akshankrithick | yes | yes | yes | yes | yes | – | yes | yes | – |
| 2021/22 | emrey3lmaz, akshankrithick, vivovinco | yes | yes | yes | yes | yes | **yes** | yes | yes | – |
| 2022/23 | emrey3lmaz, akshankrithick | yes | yes | yes | yes | yes | – | yes | yes | – |
| 2023/24 | emrey3lmaz, akshankrithick | yes | yes | yes | yes | yes | – | yes | yes | – |
| 2024/25 | emrey3lmaz, hubertsidorowicz | yes | yes | yes | yes | yes | – | yes | yes | – |
| 2025/26 | hubertsidorowicz v25 and v36, chuongtrinh | joined | joined | yes | half | yes | – | half | joined | joined |

**Brentford:**
- 2025/26 v25 lists 22 Brentford players with xG, xA, tackles by third and recoveries.
- 2025/26 v36 lists 26 Brentford players with the basic stats.
- `chuongtrinh` lists the same 26 players with Understat xG and xA. All 26 rows agree with FBref for Understat, and 25
  for SofaScore.
- Brentford appear from 2021/22, the season after their promotion.

### Which 2025/26 version of `hubertsidorowicz`?

| Version | Rows | Columns | Duplicate player rows | xG filled | Most matches played | Brentford rows |
|---|---|---|---|---|---|---|
| 24 | 2,913 | 267 | 511 (all Ligue 1) | 91.2% | 20 | 22 |
| 25 | 2,433 | 267 | 0 | 100.0% | 21 | 22 |
| 26 | 2,625 | 102 | 0 | 0.0% | 26 | 23 |
| 36 (final) | 2,839 | 102 | 0 | 0.0% | 38 | 26 |

v25 is the last version with advanced stats, and v26 has already lost them. v24 has more rows than v25 only because 511
of its Ligue 1 rows are duplicates, so v25 is the right choice for the advanced stats.

### Can the totals be trusted?

Goals and minutes were summed per league and season and compared with the cleaned Transfermarkt appearances:

- `hubertsidorowicz` 2024/25 and 2025/26: within ±0.32% for goals and ±0.31% for minutes, in all 10 league-seasons.
- `chuongtrinh` 2025/26 (its FBref columns): within ±0.12% and ±0.04%, in all 5.
- `emrey3lmaz` 2017/18 to 2024/25: within ±1.37% for goals and ±1.67% for minutes, in 39 of 40.
- `akshankrithick` 2017/18 to 2023/24: within ±1.37% and ±1.48%, in 34 of 35.
- The exception, in both `emrey3lmaz` and `akshankrithick`, is La Liga 2020/21: +7.1% goals, +4.8% to +5.0% minutes.
  The gap is on the **Transfermarkt** side:
  - The cleaned appearances add up to 862 goals against 953 from the scorelines, a gap of 91. In every other big-5
    league-season since 2017/18 the gap is 19 to 51 (median 30), which is about the number of own goals, since they are
    credited to no player.
  - 100 of the 380 games have fewer than 1,800 player-minutes. A full game has at least 1,980. No other league-season
    has more than 11 such games.
  - Both FBref tables have 923 goals. So about 61 goals and 34,482 minutes (4.8%) are missing from Transfermarkt.
- `akshankrithick`'s column `Avg Mins per Match` really holds **total** minutes. The reconciliation confirms it, so it
  has to be renamed if the table is ever used.

### The joined columns in `chuongtrinh`

As uploaded, Understat's and SofaScore's totals run above FBref's, because the join copies totals onto the wrong rows:

| League | FBref goals | Understat goals | SofaScore goals | Understat minutes vs FBref | SofaScore minutes vs FBref |
|---|---|---|---|---|---|
| GB1 | 1,005 | 1,107 (+10.1%) | 1,091 (+8.6%) | +4.8% | +4.2% |
| ES1 | 1,001 | 1,035 (+3.4%) | 1,016 (+1.5%) | +2.2% | +2.9% |
| L1 | 970 | 989 (+2.0%) | 997 (+2.8%) | +1.9% | +1.8% |
| IT1 | 900 | 954 (+6.0%) | 940 (+4.4%) | +4.3% | +4.2% |
| FR1 | 838 | 894 (+6.7%) | 882 (+5.3%) | +3.7% | +3.2% |

`joined_provider_check` keeps a row only when the player has one row in that league, the provider's goals equal FBref's,
and its minutes are within 10% of FBref's (45 minutes for cameo players, because SofaScore counts stoppage time). Rows
consistent per league: Understat 82.9 to 88.2%, SofaScore 86.5 to 91.5%. The rest are:
- players listed for two clubs in one league (16 to 46 rows per league);
- rows with no provider values (2 to 7% per league and provider);
- mis-joined players who changed league, whose provider minutes are often several times FBref's.

## Pressing

No source in scope has pressure counts after 2021/22:
- FBref's pressures were StatsBomb data and went when FBref moved to Opta in 2022. Opta's tables had none.
- StatsBomb open data has pressures, but no complete big-5 season after 2015/16.

`vivovinco` 2021/22 has both the real pressures and the stats that still exist later, so it tests how well each one
stands in for pressing. The table shows Spearman ρ for players with at least 900 minutes, within their position group:

| Stand-in | Exists in | ρ with pressures per 90 (DF / MF / FW) | ρ with attacking-third pressures (DF / MF / FW) |
|---|---|---|---|
| Tackles attempted per 90 (`Tkl`) | 2017/18 to 2024/25, 2025/26 (half) | 0.75 / 0.58 / 0.59 | 0.46 / −0.23 / 0.01 |
| Attacking-third tackles per 90 (`TklAtt3rd`) | 2017/18 to 2024/25 (`emrey3lmaz`), 2025/26 (half) | 0.58 / 0.37 / 0.38 | 0.77 / 0.48 / 0.22 |
| Tackles won + interceptions + fouls per 90 (`TklW+Int+Fls`) | every season, including the full 2025/26 and 2026/27 (`akshankrithick` has no fouls) | 0.56 / 0.49 / 0.62 | 0.19 / −0.33 / 0.12 |
| Ball recoveries per 90 (`Recov`) | 2017/18 to 2024/25, 2025/26 (half; joined from SofaScore for the full season) | −0.13 / 0.14 / 0.35 | −0.30 / −0.58 / −0.23 |
| SofaScore possession won in the attacking third | 2025/26 only (joined) | can't be validated: no season has it next to real pressures | — |

What this means:
- A **pressing-volume stand-in** is defensible.
  - In every season up to the first half of 2025/26, tackles attempted correlate at 0.58 to 0.75 with real pressures
    within each position.
  - In the full 2025/26 season, tackles won, interceptions and fouls correlate at 0.49 to 0.62.
- For **defenders' high pressing**, attacking-third tackles work well (0.77). For forwards, no stand-in does: 0.22 at
  best.
- Recoveries are not a pressing stand-in.
- These defensive stats also rise when a team has less of the ball. Story 3.5 should adjust them for possession where the
  data allows. FBref's `Touches` exists in the same seasons as the advanced stats.

## Recommendation

1. **Story 3.2 (ingest):** ingest at pinned versions, with the Sprint 1 pattern: cleaned Parquet, quality report,
   dictionary, no rows dropped, flags. The raw files stay in the kagglehub cache and are not committed.
   - `emrey3lmaz` v1: 2019/20 to 2023/24. 2017/18 and 2018/19 can be kept as history for the projection model.
   - `hubertsidorowicz`: 2024/25 v43; 2025/26 v25 (advanced stats, flagged `partial_season`) and v36 (basic stats, full
     season); optionally 2026/27 (in progress).
   - `chuongtrinh` v3, 2025/26 only: its Understat and SofaScore columns, kept only on rows that pass
     `joined_provider_check` and flagged `joined_source`. The other rows get no value from it.
   - `vivovinco` 2021/22 v3, kept apart as the validation set for the pressing stand-in.
   - `akshankrithick` v2 is not ingested. Its totals can stay as a cross-check in the quality report.
2. **Story 3.3 (matching):** match on normalised name, birth year, club, league and season. Transfermarkt has full birth
   dates, so the birth year only narrows the candidates. Players who changed club appear once per club in FBref, and
   Transfermarkt also splits by club, so the grain matches.
3. **Story 3.5 (defending and pressing):** build per-90 defending features and a **pressing stand-in labelled as such**.
   Use `Tkl` (and `TklAtt3rd` for defenders) where they exist, and `TklW+Int+Fls` for the full 2025/26 season. Shrink
   them like Story 2.3, rank them within position, and put the 2021/22 validation ρ next to each feature in the
   dictionary.
4. **Story 3.4 (own xG/xA model):** change it to a **season-level xG estimate**.
   - Train a model (XGBoost or a regularised GLM) on player-seasons that have both provider xG and the basic stats
     (2017/18 to 2025/26): shots, shots on target, penalties attempted, position and league.
   - Validate on held-out seasons and report the error.
   - Use it for 2026/27, which has basic stats only, and for the 2025/26 rows the join leaves out.
   - Where `chuongtrinh` gives a consistent Understat xG for 2025/26, compare the estimate with it as an extra check.
   - A shot-level model on StatsBomb 2015/16 would work as a model, but it couldn't be applied to the players we score,
     because no current source has shot locations.

**Provenance risk (needs your decision):**
- All the Kaggle tables were scraped from FBref, and `chuongtrinh` also from Understat and SofaScore. Their uploaders'
  MIT, CC0 and CC BY labels can't grant rights the uploaders don't hold.
  - FBref's own terms forbid automated access and competing databases, and Opta made FBref delete the advanced data.
  - SofaScore blocks automated requests, and its terms couldn't be read. Understat has no terms page we could find.
- What makes it acceptable for this project:
  - it isn't commercial;
  - the data is not redistributed (it is cached locally and gitignored);
  - FBref, Opta, Understat, SofaScore and the uploaders are credited in the docs and the app.
- If the project ever becomes commercial, these sources have to be replaced by a licensed feed. All of those are paid,
  and so out of scope today.

## Decisions for the product owner

1. **Source:** approve the FBref-derived Kaggle tables as the second source and accept the provenance risk on the terms
   above, or name a different direction. The tables are `emrey3lmaz` and `hubertsidorowicz`, plus `vivovinco` 2021/22
   for validation.
2. **2025/26 xG and xA:** accept `chuongtrinh`'s Understat columns for the full 2025/26 season, on the rows that agree
   with FBref (83 to 88% of rows, and all 26 of Brentford's), as a joined source with its own provenance risk. Or use
   only `hubertsidorowicz` v25, which covers about the first half of the season.
3. **Pressing:** accept a validated **pressing stand-in** for "presses well", labelled "defensive activity, a stand-in for
   pressing", with ρ about 0.5 to 0.77 with real pressures. Or drop pressing from scoring until a licensed source exists.
4. **Story 3.4:** pick one of these:
   - (a) a season-level xG estimate from shots (recommended);
   - (b) a shot-level xG model on StatsBomb 2015/16 or Wyscout 2017/18, which can't be applied to current players;
   - (c) drop it and use provider xG where it exists. With decision 2, that covers 2019/20 to 2025/26, but not 2026/27.
5. **New story P3 (proposed):** Transfermarkt's La Liga 2020/21 appearances are incomplete (100 of 380 games; about 61
   goals and 4.8% of minutes missing against FBref). Add the story to flag or repair the affected games in
   `player_season_features`. It is already in the backlog's proposed table.

## Product owner's decisions (2026-12-25)

1. **Source:** approved. The FBref-derived Kaggle tables are the second source (`emrey3lmaz` v1, `hubertsidorowicz`,
   and `vivovinco` 2021/22 for validation). The provenance risk is accepted on the terms above.
2. **2025/26 xG and xA:** use `chuongtrinh`'s Understat columns on the rows that agree with FBref only.
3. **Pressing:** accept defensive activity as a stand-in, labelled as such and validated against the 2021/22 pressures.
4. **Story 3.4:** (a), a season-level xG estimate from shots.
5. **Story P3:** added to the backlog as a medium-priority (Should) data-quality story.

Story 3.3 matches on birth year, as recommended, because the approved tables have no full birth date. The stories that
implement these decisions are 3.2 to 3.5 in `docs/backlog.md`, and the results are in `docs/sprints/sprint-3.md`.
