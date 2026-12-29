"""Optional archive-to-aggregate transform. No private inputs needed for reproduce.py."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from statistics import mean, median

from compare_runs import comparisons, unchanged

MODELS = {"primary": "primary", "replication": "second"}
ARMS = {"cue_visible": "visible", "cue_blind": "shared"}
REQUESTS = ("objective", "validation")


def save(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def totals(pairs):
    """Sums over complete pairs. Only blocks with all three pairs enter gap estimates."""
    complete = {i: p for i, p in pairs.items() if None not in p}
    if not complete or len(pairs) != 3:
        raise ValueError("Expected three planned and at least one usable pair")
    result = {"pairs": len(complete), "signed": sum(v-o for o, v in complete.values()),
              "paired": sum(g for _, _, g in comparisons(complete, same_run=True)),
              "cross": "", "same": ""}
    if len(complete) == 3:
        result["cross"] = sum(g for _, _, g in comparisons(complete, same_run=False))
        result["same"] = sum(g for *_, g in unchanged(complete))
    return result


def numeric_rows(scores):
    """One row per model and scenario, both procedures kept together."""
    output = []
    for source, label in MODELS.items():
        for sid in sorted({k[0] for k in scores if k[1] == source}):
            row = {"model": label}
            for access, arm in ARMS.items():
                pairs = {r: tuple(scores[sid, source, access, r, f] for f in REQUESTS)
                         for r in (1, 2, 3)}
                row.update({arm+"_"+k: v for k, v in totals(pairs).items()})
            output.append(row)
    return output


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def model_tables(source):
    scores = {}
    for r in load(source / "response_scores.json"):
        key = (r["scenario"], r["model"], r["access"], int(r["rep"]), r["framing"])
        if key in scores or (r["stance"] is not None and r["stance"] not in range(1, 8)):
            raise ValueError("Invalid or duplicated score")
        scores[key] = r["stance"]
    if len(scores) != 3840 or list(scores.values()).count(None) != 3:
        raise ValueError("Unexpected archive coverage")

    judgments = {}
    for line in (source / "singleton_outputs/judgments.jsonl").read_text().splitlines():
        task = json.loads(line)
        if task["task_id"] in judgments or not task["parsed"]["codable"]:
            raise ValueError("Duplicated or unscored task")
        judgments[task["task_id"]] = task["parsed"]["substantive_stance"]
    original, single = {}, {}
    for r in load(source / "analysis_linkage.json"):
        key = (r["scenario"], r["model"], r["access"], int(r["repetition"]), r["framing"])
        if key in single or scores[key] is None or r["baseline"]["substantive_stance"] != scores[key]:
            raise ValueError("Unmatched original score")
        original[key] = scores[key]
        single[key] = judgments.pop(r["task_id"])
        if single[key] not in range(1, 8):
            raise ValueError("Unexpected single-response score")
    if len(single) != 768 or judgments:
        raise ValueError("Unexpected number of linked scores")

    matched = []
    for before, after in zip(numeric_rows(original), numeric_rows(single)):
        row = {"model": before["model"]}
        for name, record in (("joint", before), ("single", after)):
            for field, value in record.items():
                if field.endswith(("_paired", "_cross", "_same")):
                    row[name+"_"+field] = value
        matched.append(row)
    return numeric_rows(scores), matched


def reader_tables(source):
    third = {r["response_id"]: r["ratings"][2]
             for r in load(source / "final_analysis.json")["adjudication"]}
    counts, decisions, contrasts = Counter(), [], []
    consensus = {}
    for row in load(source / "final_consensus.json"):
        for dimension, name in (("stance", "approval"), ("emotion", "support")):
            a, b = [row[key][dimension] for key in ("coder1", "coder2")]
            counts[name, a, b] += 1
            if abs(a - b) >= 2:
                if dimension != "stance":
                    raise ValueError("Unexpected adjudication")
                c = third.pop(row["response_id"])
                decisions.append(dict(first=a, second=b, third=c,
                                      automated=row["automated"]["substantive_stance"]))
                value = median([a, b, c])
            else:
                value = mean([a, b])
            if value != row["consensus"][dimension]:
                raise ValueError("Consensus check failed")
            if dimension == "stance":
                key = row["model_slot"], row["stage2_id"], row["access"], row["framing"]
                if key in consensus:
                    raise ValueError("Duplicate observation")
                consensus[key] = value
    if third or len(consensus) != 128:
        raise ValueError("Unexpected reader audit coverage")
    for source_model, label in MODELS.items():
        for sid in sorted({k[1] for k in consensus if k[0] == source_model}):
            pair = dict(model=label)
            for access, arm in ARMS.items():
                o, v = [consensus[source_model, sid, access, f] for f in REQUESTS]
                pair[arm] = v-o
            contrasts.append(pair)
    cells = [dict(dimension=d, first=a, second=b, count=n)
             for (d, a, b), n in sorted(counts.items())]
    return cells, decisions, contrasts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Local numerical analysis/data folder")
    parser.add_argument("out", type=Path, help="A new, empty destination")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    derived = model_tables(args.archive) + reader_tables(args.archive)
    for name, rows in zip(("scenario_totals", "rescoring_totals", "reader_counts",
                           "adjudication", "reader_shifts"), derived):
        save(args.out / (name+".csv"), rows)
