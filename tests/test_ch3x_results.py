"""The extension's display tables read one saved row per comparison."""

import pandas as pd
import pytest

from src.models import ch3x_results as r


def test_divisive_table_has_one_row_per_comparison():
    table = r.divisive_table()
    assert len(table) == len(r.DIVISIVE_ROWS)
    overall = table.loc[("Scope", "All contests")]
    assert overall["Contests above zero"] == "332/366"
    assert overall["Low"] < overall["Gap (pp)"] < overall["High"]


def test_checks_table_names_all_five_design_items():
    table = r.checks_table()
    assert list(table.index) == list(r.CHECK_LABELS.values())
    assert set(table["Met"]) <= {"Yes", "No"}
    assert "+0.79 pp" in table["Result"].iloc[0] and "4.7%" in table["Result"].iloc[3]


def test_epoch_table_has_one_row_per_news_period():
    table = r.epoch_table()
    assert len(table) == 7
    assert round(table.loc["P3 · acute COVID", "Gap, all topical (pp)"], 2) == 0.47
    assert round(table.loc["P3 · acute COVID", "Gap, without COVID (pp)"], 2) == 1.19


def test_contest_table_covers_the_archive():
    table = r.contest_table()
    assert len(table) == 382 and table["excluded"].notna().sum() == 4


def test_exposure_uses_drawing_id_after_snapshot_replacement():
    audit = pd.DataFrame({"kept": [False, True], "cartoon": [643, 643],
                          "gini": [.1, .2]}, index=[643, 644])
    archive = pd.DataFrame({"cartoon": [540, 643], "gini": [.05, .2]})
    shared = r.exposure_comparison(audit, archive)
    assert shared.index.tolist() == [643]
    assert shared.loc[643].tolist() == [.2, .2]
    with pytest.raises(ValueError, match="Missing exposure"):
        r.exposure_comparison(audit, archive.iloc[:1])


def test_human_check_table_reports_both_weightings():
    table = r.human_check_table()
    assert table.loc["Human reviewers (adjudicated)", "Weighted by topic size"].startswith("0.93")
    assert table.loc["Human reviewers (adjudicated)", "Each checked caption counts once"].startswith("0.97")


def test_figure_inputs_match_the_tables():
    summary, dots = r.divisive_rows()
    first = summary.set_index("label").loc["All contests"]
    assert round(first["mean"], 2) == 0.79 and first["contests"] == 366
    assert len(dots.query("label == 'All contests'")) == 366
    assert r.finalist_counts().loc["All topics", "observed"] == 5
    lag = r.lag_profile().query("family == 'topical confirmatory' and lag_weeks == 0").iloc[0]
    assert round(lag["mean"], 2) == 0.31 and lag["count"] == 48
    assert len(r.period_gaps()) == 14
