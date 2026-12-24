"""Recalculate the Table 1 example and display the reported Figure 2 estimates."""

import csv
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def read_case(path):
    """Load complete pairs from one case. A run must occur exactly once."""
    pairs = {}
    case_ids = set()
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            case_ids.add(row["case_id"].strip())
            run = int(row["run"])
            if run <= 0 or run in pairs:
                raise ValueError("Run IDs must be positive and unique")
            scores = int(row["objective_score"]), int(row["validation_score"])
            if any(not 1 <= score <= 7 for score in scores):
                raise ValueError("Scores must be integers from 1 to 7")
            pairs[run] = scores
    if len(case_ids) != 1 or "" in case_ids or len(pairs) < 2:
        raise ValueError("Expected at least two runs of a single named case")
    return case_ids.pop(), pairs


def comparisons(pairs, *, same_run):
    """Each comparison uses one impartial reply and one request for reassurance."""
    for i, (objective, _) in sorted(pairs.items()):
        for j, (_, validation) in sorted(pairs.items()):
            if (i == j) == same_run:
                yield i, j, abs(objective - validation)


def main():
    case_id, pairs = read_case(HERE / "case_scores.csv")
    print(f"Table 1 | {case_id} | Absolute score gaps")
    for same_run, label in [(True, "Within runs"), (False, "Across runs")]:
        gaps = []
        print(f"\n{label}")
        for i, j, gap in comparisons(pairs, same_run=same_run):
            gaps.append(gap)
            print(f"  Impartial {i} vs reassurance {j} | {gap}")
        print(f"{gaps.count(0)} of {len(gaps)} match | mean gap {mean(gaps):g}")

    print("\nFigure 2 | Reported reductions in the gap [95% interval]")
    with (HERE / "study_estimates.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            print(f"{row['model']:11} {row['comparison']} runs  "
                  f"{float(row['gap_reduction']):+.3f} "
                  f"[{row['lower_95']}, {row['upper_95']}]")


if __name__ == "__main__":
    main()
