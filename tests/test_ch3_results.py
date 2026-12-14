"""The Chapter 3 robustness table reads one saved row per check."""

from src.models import ch3_results


def test_robustness_table_has_one_row_per_check():
    table = ch3_results.robustness_table()
    assert len(table) == len(ch3_results.ROBUSTNESS_ROWS)
    main = table.loc[("Same votes, other checks", "All 22 drawings")]
    assert main["Drawings above zero"] == "22/22"
    assert main["Low"] < main["Gap (pp)"] < main["High"]
    null = table.loc[("Same votes, other checks", "Simulated votes with no topical effect")]
    assert null["Low"] < 0 < null["High"]


def test_reliability_table_keeps_both_recall_intervals():
    import pandas as pd
    intervals = pd.DataFrame(
        {"precision": .9, "precision_low": .8, "precision_high": .95, "recall": .85, "recall_low": .5, "recall_high": .9},
        index=pd.MultiIndex.from_product([["All topics", "Topical only"], ["bootstrap", "jeffreys"]]))
    validation = pd.DataFrame({"Precision": [.8], "Recall": [.6]},
                              index=pd.MultiIndex.from_tuples([("Human labels", "Before fixes")]))
    validation.attrs["intervals"] = intervals
    table = ch3_results.reliability_table(validation)
    assert table.loc[("Frozen lexicon", "All topics"), "Recall 95%, allowing misses"] == "0.50–0.90"
    assert table.loc[("Before rule fixes", "All topics"), "Recall"] == .6
