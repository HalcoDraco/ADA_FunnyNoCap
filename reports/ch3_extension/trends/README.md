# Wikipedia trends 2016-01-01 .. 2024-06-30 (Chapter 3 extension)

Code: `src/models/ch3x_trends.py` (functions), `src/scripts/ch3x_trends.py` (commands),
`tests/test_ch3x_trends.py` (synthetic data, no network). Downloads go through the cached
fetchers of `src/data/wikipedia.py` (1 s pause between requests, retries on 429/5xx); the core
Chapter 3 code is not modified.

## Commands (from the repo root)

```bash
PY=/Users/zhiqian/miniconda3/envs/ada/bin/python
$PY -m src.scripts.ch3x_trends --download top        # daily top-1000 lists
$PY -m src.scripts.ch3x_trends --download articles   # resolve titles -> data/lexicon/ext_articles.csv
                                                     #   + data/lexicon/wikipedia_ext_titles.json
$PY -m src.scripts.ch3x_trends --download pageviews  # daily views of every title summed per article
$PY -m src.scripts.ch3x_trends --download retry      # fetch again new cache files holding a 404 (empty list)
$PY -m src.scripts.ch3x_trends                       # build the tables (+ desktop-share bot check)
$PY -m src.scripts.ch3x_trends --manifest            # freeze -> data/lexicon/wikipedia_ext_manifest.csv
.venv/bin/python -m pytest tests/test_ch3x_trends.py -q
```

Every request is cached as a file under `data/raw/wikipedia/` (`top/`, `top_retry/`,
`top_access/`, `pageviews/`, `pageviews_ext/`, `pageviews_monthly/`, `redirects/`,
`ext_titles/`). An interrupted download is resumed by running the same command again; once
everything is cached all commands run offline (the build takes about 20 s).
`cache_before.txt` lists the cache files that existed before this download (the 2018-10..2019-04
core cache); the manifest covers only the files created after it (8,234 files, 670 MB).
`download_log.json` records when each download finished, how long it took and which answers
stayed empty.

## Runtime (12-13 Dec 2026, CET)

| step | time | requests |
|---|---|---|
| `--download top` | 70 min (4,172 s) | 2,892 new days (212 days 2018-10..2019-04 were cached) |
| refetch of top days answered 404 (two manual passes + `--download retry`) | about 25 min | 142 days, 140 recovered |
| `--download articles` | 3 min | 87 articles (existence, search, redirects, double redirects) |
| `--download pageviews`, first pass (module cache) | 87 min | 3,962 titles |
| `--download pageviews`, case-safe pass (see caveats) | 9 min (538 s) | 350 titles |
| first build (bot check downloads) | 28 min (1,700 s) | 2 x 574 monthly series |
| build / manifest once cached | 20 s / 30 s | none |

## Files

| file | content |
|---|---|
| `weekly_top.csv` | per contest (all 382 rows of `contests.csv`, with `epoch`, `date_quality`, `excluded`) the 100 content articles with most views summed over the submission window `sub_start`..`submission_end`; `views` counts only the days the article is in the daily top 1000 (lower bound); `days_listed`, `best_rank`; `bot_suspect` where checked (epoch candidates only) |
| `spikes.csv` | article-weeks (Monday-Sunday, `week_start`) whose listed views are >= 5x the article's median week over 2016-2024; unlisted days count at the day's top-1000 cutoff in the median, so `ratio` is a lower bound; `epoch` of the week (nearest contest deadline); `bot_suspect` where checked |
| `epoch_top_trends.csv` | per epoch the 60 most viewed articles (`trend_rank` 1-60) that are not `evergreen` (in the weekly top 100 in >= 50% of all weeks 2016-2024), not `non_news` (Deaths in <year>, List of ..., <year> in ...) and not `bot_suspect` (desktop share of the epoch's user views >= 0.85 or <= 0.05); excluded pages that would have entered are kept with an empty `trend_rank`; `top_share` is the share of the epoch's weeks in the weekly top 100 |
| `daily_views.csv` | date x resolved article (87 columns), user-agent views summed over the titles of `data/lexicon/wikipedia_ext_titles.json` |
| `summary.md` | coverage, top trends per epoch, exclusions, spikes, per-article totals, renamed titles |
| `data/lexicon/ext_articles.csv` | candidate_topic, requested_title, resolved_title, n_redirects (titles summed besides the resolved one), note |
| `data/lexicon/wikipedia_ext_titles.json` | resolved article -> every title whose views are summed |
| `data/lexicon/wikipedia_ext_manifest.csv` | path, bytes, sha256, modified, downloaded_at of every new cache file |

## Caveats

- **Case-insensitive disk.** `src/data/wikipedia.py` names cache files `quote(title)`; on macOS
  'Twitter' and 'TWITTER' share one file and the first title fetched wins (272 groups of
  colliding redirect titles here). The extension never trusts such a file: `views_exact` reuses
  a module cache answer only if it names the title (or is empty and nothing collides), otherwise
  it fetches into `pageviews_ext/` with a hash in the name. Plain `pageviews(...,
  redirects_too=True)` would have counted e.g. 'Donald_Trump' three times.
- **API 404 for days it has.** The all-access top endpoint answered 404 for 142 of the new days
  (and 8 cached core days); most answered 200 minutes later. New empty files were deleted and
  fetched again; days still empty are fetched into `top_retry/`, and the 2 left
  (2020-01-24, 2024-01-21) are rebuilt from the desktop + mobile-web + mobile-app lists.
- Redirect lists are those of the download date. Former titles that now hold another article
  are added by hand (`EXTRA_TITLES`: '2022 Russian invasion of Ukraine'). A title that redirects
  to a broader article (Quiet quitting -> Work-to-rule) brings that article's own views too.
- The 'user' agent still contains automated traffic; the desktop-share rule flags the obvious
  cases among the epoch candidates only (e.g. 404.php, United States Senate 2020, Bible,
  Cleopatra, XXX pages). Some remain (Microsoft Office, Index (statistics), Pornhub).
