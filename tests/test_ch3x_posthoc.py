"""Synthetic tests for the post hoc checks of the Chapter 3 extension (src/scripts/ch3x_posthoc.py)."""

import numpy as np
import pandas as pd

from src.models import ch3x_groups as cg
from src.scripts import ch3x_posthoc as ph

LEXICON = {
    "covid": {"kind": "news_event", "set": "confirmatory", "active": [["2020-03-01", None]]},
    "trump": {"kind": "persistent_politics", "set": "confirmatory", "active": [["2015-06-16", None]]},
    "wordle": {"kind": "news_event", "set": "exploratory", "active": [["2022-01-01", "2022-12-31"]]},
    "amazon": {"kind": "control", "set": "confirmatory"},
    "karen_ctl": {"kind": "control", "set": "exploratory"},
}


def _frame():
    df = pd.DataFrame({"cartoon": [1] * 7, "submission_end": pd.to_datetime(["2022-06-05"] * 7)})
    tags = pd.DataFrame(False, index=df.index, columns=list(LEXICON))
    tags.loc[0, ["amazon", "wordle"]] = True      # control + exploratory topical: the gap
    tags.loc[1, ["amazon", "wordle", "covid"]] = True  # confirmatory topical too: topical
    tags.loc[2, "amazon"] = True                  # control
    tags.loc[3, "wordle"] = True                  # exploratory only
    tags.loc[4, ["karen_ctl", "wordle"]] = True   # exploratory only (no confirmatory match)
    tags.loc[5, ["amazon", "karen_ctl"]] = True   # control (no topical match of any set)
    return df, tags                               # row 6: plain


def test_gap_masks_match_captions_outside_every_group():
    df, tags = _frame()
    gap = ph.gap_masks(tags, LEXICON)
    assert list(gap) == [True, False, False, False, False, False, False]
    flags, _ = cg.caption_flags(df, LEXICON, tags, set())
    in_group = flags[["topical", "control", "out_of_window", "plain", "exploratory_only"]].any(axis=1)
    assert gap.equals(~in_group)


def test_finalist_split_rows_blocks_and_expected():
    fin = pd.DataFrame({"matched": [2, 3, 0, 1], "topical_finalists": [1, 0, 0, 1],
                        "share_all": [0.1, 0.2, 0.5, 0.05], "diff": [0.4, -0.2, np.nan, 0.95],
                        "regime": ["A2", "A3", "A3", "U"], "epoch": ["P3", "P4", "P5", "P1"]})
    rows = pd.DataFrame(ph.finalist_split_rows(fin)).set_index(["split", "level"])
    assert rows.loc[("all", "all"), "contests"] == 3  # the contest without a matched finalist is left out
    assert rows.loc[("all", "all"), "topical_finalists"] == 2
    assert np.isclose(rows.loc[("all", "all"), "expected"], 2 * 0.1 + 3 * 0.2 + 1 * 0.05)
    assert np.isclose(rows.loc[("epoch_block", "P3-P4"), "expected"], 0.8)
    assert rows.loc[("epoch_block", "outside P3-P4"), "finalists"] == 1
