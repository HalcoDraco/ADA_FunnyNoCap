"""Caption groups of the Chapter 3 extension (src/models/ch3x_groups.py), on synthetic data."""

import numpy as np
import pandas as pd

from src.models import ch3x_groups as cg

LEXICON = {
    "shutdown": {"kind": "news_event", "source": "v1", "active": [["2019-01-01", "2019-01-31"]]},
    "covid": {"kind": "news_event", "source": "burst", "active": [["2020-03-01", None]]},
    "trump": {"kind": "persistent_politics", "source": "v1", "active": [["2015-06-16", None]]},
    "amazon": {"kind": "control", "source": "v1"},
}


def frame():
    df = pd.DataFrame({
        "cartoon": [1, 1, 1, 2, 2, 2],
        "submission_end": pd.to_datetime(["2019-01-13"] * 3 + ["2019-06-02"] * 3),
        "caption": list("abcdef"),
    })
    tags = pd.DataFrame(False, index=df.index, columns=list(LEXICON))
    tags.loc[0, "shutdown"] = True   # in window
    tags.loc[3, "shutdown"] = True   # out of window
    tags.loc[1, "amazon"] = True     # control in an image pair
    tags.loc[4, "trump"] = True      # persistent, in window
    return df, tags


def test_caption_flags_split_window_image_and_plain():
    df, tags = frame()
    flags, inside = cg.caption_flags(df, LEXICON, tags, {("amazon", 1)})
    assert list(flags.topical) == [True, False, False, False, True, False]
    assert list(flags.out_of_window) == [False, False, False, True, False, False]
    assert list(flags.plain) == [False, False, True, False, False, True]
    assert list(flags.control_image) == [False, True, False, False, False, False]
    assert flags.free.equals(flags.topical) and not flags.image.any()
    assert list(flags.new_topics) == [False] * 6 and flags.v1_topics.equals(flags.topical)
    assert not (flags.topical & flags.plain).any() and not (flags.out_of_window & flags.plain).any()
    assert inside.loc[0, "shutdown"] and not inside.loc[3, "shutdown"]


def test_neighbour_ratio_and_rule_pairs():
    cartoon = np.repeat(np.arange(30), 100)
    tags = pd.DataFrame({"trump": np.zeros(3000, bool), "amazon": np.zeros(3000, bool)})
    tags.loc[np.arange(30) * 100, "trump"] = True       # one caption per cartoon: share 1%
    tags.loc[1500:1509, "trump"] = True                  # cartoon 15: 11 captions
    tags.loc[2000:2003, "amazon"] = True                 # cartoon 20: 4 captions, below min_n
    kinds = pd.Series({"trump": "persistent_politics", "amazon": "control"})
    assert cg.rule_pairs(tags, cartoon, kinds) == {("trump", 15)}
    share = pd.DataFrame([[0.0, 0.1, 0.0]], index=["t"], columns=[1, 2, 3])
    ratio = cg.neighbour_ratio(share, neighbours=1)
    assert ratio.loc["t", 2] == np.inf and ratio.loc["t", 1] == 0
