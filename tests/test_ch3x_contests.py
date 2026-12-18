"""Contest table of the Chapter 3 extension (src/models/ch3x_contests.py)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.models import ch3x_contests as cx


def test_epochs_cover_the_archive_without_overlap():
    numbers = [n for _, first, last, _ in cx.EPOCHS for n in range(first, last + 1)]
    assert numbers == list(range(510, 896))
    assert cx.epoch_of(635) == "P1" and cx.epoch_of(700) == "P3" and cx.epoch_of(509) is None


def test_regime_block_and_rule():
    assert cx.regime_block(512, "RoundRobin") == "U"
    assert cx.regime_block(650, "lil-KLUCB") == "U"
    assert cx.regime_block(530, "LilUCB") == "A1"
    assert cx.regime_block(700, None) == "A2" and cx.regime_block(741, None) == "A3"
    rng = np.random.default_rng(0)
    score = rng.uniform(1, 3, 2000)
    flat = cx.spread_stats(rng.poisson(100, 2000) + 1, score)
    assert cx.regime_rule(flat) == "U"
    heavy = cx.spread_stats(np.exp(3 * (score - 1)).round() + 5, score)
    assert cx.regime_rule(heavy) == "strong"
    broken = cx.spread_stats(rng.poisson(100, 2000) + 1, np.full(2000, 1.01))
    assert cx.regime_rule(broken) == "X"


def test_fill_dates_interpolates_inside_and_extrapolates_outside():
    table = pd.DataFrame({"official": [1, 2, 3, 4, 5]})
    dates = pd.DataFrame({"official": [1, 3], "submission_end": pd.to_datetime(["2020-01-05", "2020-01-19"]),
                          "date_quality": "exact"})
    out = cx.fill_dates(table, dates)
    assert list(out.date_quality) == ["exact", "interpolated", "exact", "approx", "approx"]
    assert out.submission_end.iloc[1] == pd.Timestamp("2020-01-12")
    assert out.submission_end.iloc[4] == pd.Timestamp("2020-02-02")
    assert (out.submission_end - out.sub_start).dt.days.eq(6).all()


def test_sunday_snapping():
    days = pd.to_datetime(["2016-03-07", "2016-03-08", "2016-03-06", "2016-03-10", "2016-03-11"])
    assert list(cx.sunday_on_or_before(days).dt.strftime("%m-%d")) == ["03-06", "03-06", "03-06", "03-06", "03-06"]
    assert list(cx.nearest_sunday(days).dt.strftime("%m-%d")) == ["03-06", "03-06", "03-06", "03-13", "03-13"]


NEXTML = Path("data/raw/nextml")
ARCHIVE_READY = ((NEXTML / "nyc_winners2.json").is_file()
                 and (NEXTML / "info-510-thru-659.yaml").is_file()
                 and len(list((NEXTML / "summaries").glob("*.csv"))) >= 397)


@pytest.mark.skipif(not ARCHIVE_READY, reason="run python src/scripts/download_v3_sources.py --full-archive")
def test_contest_table_on_the_real_archive():
    table = cx.contest_table()
    usable = table[table.excluded.isna()]
    assert len(table) == 382 and len(usable) == 378
    assert int(usable.n_captions.sum()) == 2_255_867
    assert set(table.loc[table.excluded.notna(), "cartoon"]) == {591, 592, 599, 600}
    uniform = table.set_index("cartoon").loc[list(cx.EVEN_EXPOSURE_CONTESTS)]
    assert list(uniform.file) == [stem for stem, _ in cx.EVEN_EXPOSURE_CONTESTS.values()]
    assert list(uniform.official) == [off for _, off in cx.EVEN_EXPOSURE_CONTESTS.values()]
    assert (uniform.regime == "U").all()
    exact = table[table.date_quality.isin(["exact", "derived", "corrected"])]
    assert (exact.submission_end.dt.day_of_week == 6).all()  # every deadline is a Sunday
    assert table.submission_end.is_monotonic_increasing
