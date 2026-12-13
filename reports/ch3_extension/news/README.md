# Wikipedia Current events, 2016-2024 (Chapter 3 extension, news tables)

Source: the daily pages `Portal:Current events/<YYYY> <Month> <D>` of English Wikipedia, 1 January
2016 to 30 June 2024 (3,104 days), fetched through `src/data/wikipedia.py` (MediaWiki API, 50 pages
per call, 1 s pause) into the git-ignored cache `data/raw/wikipedia/current_events/<day>.json`.
The 212 days 2018-10-01..2019-04-30 were already cached by the core Chapter 3 (downloaded
2026-11-05 15:28:50-56 UTC) and were reused, not refetched. The other 2,892 days were downloaded on
**2026-12-12 between 22:53:23 and 22:55:18 UTC** (latest revision at that time; per-day metadata in
`data/raw/wikipedia/current_events_rev/<day>.json`, with `fetched_at`).

## Commands (from the repository root)

```bash
# 1. Download the missing days (about 2 minutes; cached days are skipped)
python -c "from src.data import wikipedia as w; w.fetch_current_events('2016-01-01', '2024-06-30')"

# 2. Pin every day to its MediaWiki revision (one API call per day: 66 minutes on 12 Dec 2026)
python -m src.scripts.wikipedia_revisions --start 2016-01-01 --end 2024-06-30 \
    --as-of 2026-12-12T22:55:18Z --out data/lexicon/current_events_revisions_ext.csv

# 3. Build the tables (a few seconds offline; --resolve asks the API for redirects of the
#    linked titles once, 23 minutes on 13 Dec 2026, 54,456 titles; later runs read data/raw/wikipedia/ch3x_news/resolved_titles.json)
python -m src.scripts.ch3x_news --resolve --out reports/ch3_extension/news

# Tests (synthetic data, no network)
python -m pytest tests/test_ch3x_news.py -q
```

Step 1 is also done by `python -m src.scripts.ch3x_news --download`. The core revision table
`data/lexicon/current_events_revisions.csv` is not touched.

## Revision pinning (as-of 2026-12-12T22:55:18Z)

`data/lexicon/current_events_revisions_ext.csv` has one row per day (`REVISION_COLUMNS` of
`src.data.wikipedia`): the latest revision at the as-of time, its SHA-1 and whether it equals the
cached text (`matches_cache`). An exact page is
`https://en.wikipedia.org/w/index.php?oldid=<revid>&action=raw`.

Result: 3,104 days, all with a revision; 3,103 match the cached text. revid 807078939..1391156831,
revision timestamps 2017-10-25..2026-12-12 (later clean-ups). The one mismatch is
**2019-02-04**: its page was edited on 2026-12-02, after the core download, so the cache holds the
revision pinned by the core table (`current_events_revisions.csv`: revid 1084449357), not the
revision 1389250803 that was current at the as-of time. All other 211 core days have the same
revid in both tables.

## Files

| file | content |
|---|---|
| `coverage.csv` | per day: cached, page exists, bullet items, links parsed, links outside bullet lines, characters |
| `daily_links.csv` | `day, article, resolved, count`: bullet items of the day linking the article (raw link title, current title after redirects) |
| `weekly_news.csv` | per usable contest (`contests.csv`, 378): `cartoon, epoch, date_quality, sub_start, submission_end, rank, article, mentions, days` over the 7-day submission window (both ends included), article = resolved title |
| `epoch_top_news.csv` | per epoch P0..P6: the 60 articles linked on most days between the first `sub_start` and the last `submission_end` of its contests, with mentions and first/last day |
| `summary.md` | coverage, volume by year, top and distinctive stories per epoch |

Definitions: a *mention* is one bullet item linking the article (an item that links it twice counts
once); *days* is the number of distinct days with a mention. Links to non-article pages (`File:`,
`Category:`, `Portal:`, ...) are dropped. `resolved` uses today's redirects (not pinned): it merges
renamed articles and link variants (12,852 of the 54,456 raw titles redirect; e.g.
`Islamic_State_of_Iraq_and_the_Levant` -> `Islamic_State`, `Coronavirus_disease_2019` -> `COVID-19`,
`Israel–Hamas_war` -> `Gaza_war`, `Russian_invasion_of_Ukraine` -> `Russo-Ukrainian_war_(2022–present)`).
Articles that are still separate pages today are not merged (`2022_Russian_invasion_of_Ukraine`
stays apart from `Russo-Ukrainian_war_(2022–present)`).

`weekly_news.csv` and `epoch_top_news.csv` follow the dates and epochs in `contests.csv` at build
time: rebuild them (step 3, a few seconds offline) whenever the contest dates change. The current
tables were built on 2026-12-13 00:25 UTC from `contests.csv` with SHA-1
`7003bb01c6e3f575effaf177e903ee1d64a08c8a` (378 usable contests).

## Caveats

- The pages are a retrospective record: no pinned revision is older than October 2017, and by year
  of the pinned revision there are 1 (2017), 36 (2018), 21 (2019), 20 (2020), 42 (2021), 992 (2022),
  408 (2023), 512 (2024), 327 (2025) and 745 (2026). Most are later clean-ups, not the text readers
  saw that week (as in the core chapter).
- Category headers changed format in Nov-Dec 2020 (`;Armed conflicts and attacks` before,
  `'''Armed conflicts and attacks'''` after). `parse_current_events` reads only the `;` form, so
  the `category` field is empty from December 2020 on; links and items are unaffected and no
  output here uses the category.
- Volume is not constant: 45-60 links per day in 2016-2019, 90-112 in 2020-2021 (daily COVID
  items), 59-70 in 2022-2024. Compare counts within a period or normalise by day totals.
- Generic articles (United States, Russia, Donald Trump, long wars, `Civilian`, `Airstrike`)
  dominate raw rankings; `summary.md` also lists the stories in the top 60 of a single epoch.
