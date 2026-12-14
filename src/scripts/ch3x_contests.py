"""Build the curated contest table of the Chapter 3 extension (reports/ch3_extension/contests.csv).

Usage: python -m src.scripts.ch3x_contests [--out reports/ch3_extension/contests.csv]
Reads every chosen NextML summary file once (about a minute).
"""

import argparse
import os

from src.models import ch3x_contests as cx


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=cx.CONTESTS)
    args = parser.parse_args()
    table = cx.contest_table()
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    table.to_csv(args.out, index=False, date_format="%Y-%m-%d", float_format="%.6g")
    usable = table[table.excluded.isna()]
    print(f"{len(table)} cartoons, {len(usable)} usable, {int(usable.n_captions.sum()):,} captions")
    print(usable.groupby(["regime", "regime_rule"]).size().to_string())
    print(usable.groupby("epoch").agg(cartoons=("cartoon", "size"), first=("submission_end", "min"),
                                      last=("submission_end", "max")).to_string())
    print(usable.date_quality.value_counts().to_string())


if __name__ == "__main__":
    main()
