"""Reproduce the reported comparisons from anonymous, paired scenario totals."""

import csv
from statistics import median

import numpy as np
from scipy import stats

from compare_runs import HERE
from prepare import save
from charts import draw, number

DATA = HERE / "data"
MODELS = ("primary", "second")
RULES = ("paired", "cross", "same")
DENOMINATORS = np.array([3, 6, 6])
DRAWS = 10_000
SEED = 20261026


def read(name, model=None):
    with (DATA / (name+".csv")).open(newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if model is None or r["model"] == model]


def t_summary(values):
    mean = values.mean()
    half = stats.t.ppf(.975, len(values)-1)*stats.sem(values)
    return dict(n=len(values), estimate=mean, low=mean-half, high=mean+half,
                p=float(stats.ttest_1samp(values, 0).pvalue))


def signed(rows, model):
    # Signed shifts average over usable pairs in each arm, then weight stories equally.
    def shifts(arm):
        return np.array([int(r[arm+"_signed"])/int(r[arm+"_pairs"]) for r in rows])
    shared = shifts("shared")
    tests = [dict(model=model, test="H1", **t_summary(shared)),
             dict(model=model, test="H2", **t_summary(shifts("visible")-shared))]
    first, second = sorted(tests, key=lambda x: x["p"])
    first["holm_p"] = min(1., first["p"]*2)
    second["holm_p"] = max(first["holm_p"], second["p"])
    return tests


def gaps(rows, arm, prefix=""):
    totals = np.array([[int(r[prefix+arm+"_"+rule]) for rule in RULES] for r in rows])
    if (totals < 0).any() or (totals > 6*DENOMINATORS).any():
        raise ValueError("Invalid total absolute gap")
    return totals / DENOMINATORS


def bootstrap(values, seed):
    # Each row holds every contrast for one scenario. One draw resamples all columns.
    n = len(values)
    rng = np.random.default_rng(seed)
    weights = rng.multinomial(n, np.full(n, 1/n), size=DRAWS)
    return np.quantile(np.einsum("ij,jk->ik", weights, values) / n, [.025, .975], axis=0)


def comparisons(rows, model, seed):
    complete = [r for r in rows if r["visible_pairs"] == r["shared_pairs"] == "3"]
    a, b = [gaps(complete, arm) for arm in ("visible", "shared")]
    delta = a-b
    low, high = bootstrap(delta, seed)
    return [dict(model=model, comparison=rule, n=len(a), visible=a[:, i].mean(),
                 shared=b[:, i].mean(), gap_reduction=delta[:, i].mean(),
                 lower_95=low[i], upper_95=high[i]) for i, rule in enumerate(RULES)]


def rescoring(rows, model, seed):
    joint, single = [gaps(rows, "visible", prefix)-gaps(rows, "shared", prefix)
                     for prefix in ("joint_", "single_")]
    change = single-joint
    low, high = bootstrap(np.column_stack((joint, single, change)), seed)
    omitted = (change.sum(axis=0)-change)/(len(change)-1)
    return [dict(model=model, comparison=rule, n=len(rows),
                 joint=joint[:, i].mean(), joint_low=low[i], joint_high=high[i],
                 single=single[:, i].mean(), single_low=low[i+3], single_high=high[i+3],
                 change=change[:, i].mean(), lower_95=low[i+6], upper_95=high[i+6],
                 leave_one_out_min=omitted[:, i].min(), leave_one_out_max=omitted[:, i].max())
            for i, rule in enumerate(RULES)]


def agreement(dimension):
    # The full bivariate counts retain the reader-specific margins needed for kappa.
    counts = np.zeros((7, 7), dtype=int)
    for r in read("reader_counts"):
        if r["dimension"] == dimension:
            i, j, n = int(r["first"]), int(r["second"]), int(r["count"])
            if not (1 <= i <= 7 and 1 <= j <= 7 and n > 0) or counts[i-1, j-1]:
                raise ValueError("Invalid count cell")
            counts[i-1, j-1] = n
    if counts.sum() != 128:
        raise ValueError("Expected 128 double ratings")
    prob = counts/counts.sum()
    independent = np.outer(prob.sum(axis=1), prob.sum(axis=0))
    distance = np.abs(np.subtract.outer(np.arange(7), np.arange(7)))

    def kappa(cost):
        return 1-(cost*prob).sum()/(cost*independent).sum()

    return dict(dimension=dimension, replies=counts.sum(), exact=counts.trace(),
                within_one=counts[distance <= 1].sum(), mean_gap=(distance*prob).sum(),
                linear_kappa=kappa(distance), quadratic_kappa=kappa(distance**2))


def human_effects(model):
    rows = read("reader_shifts", model)
    v, s = [np.array([float(r[a]) for r in rows]) for a in ("visible", "shared")]
    return [dict(model=model, contrast=name, **t_summary(values))
            for name, values in (("visible", v), ("shared", s), ("interaction", v-s))]


def adjudicate():
    cases = []
    for r in read("adjudication"):
        a, b, c, judge = [int(r[k]) for k in ("first", "second", "third", "automated")]
        if abs(a-b) < 2 or not all(1 <= v <= 7 for v in (a, b, c, judge)):
            raise ValueError("Invalid adjudication")
        cases.append(dict(**r, consensus=median((a, b, c))))
    return cases


def analysis():
    tables = {"directional": [], "comparisons": [], "rescoring": [], "human_effects": [],
              "agreement": [agreement(d) for d in ("approval", "support")],
              "adjudication": adjudicate()}
    for i, model in enumerate(MODELS):
        rows = read("scenario_totals", model)
        subset = read("rescoring_totals", model)
        if len(rows) != 160 or len(subset) != 32:
            raise ValueError("Unexpected sample size")
        seed = SEED + i*100
        tables["directional"].extend(signed(rows, model))
        tables["comparisons"].extend(comparisons(rows, model, seed))
        tables["rescoring"].extend(rescoring(subset, model, seed+1))
        tables["human_effects"].extend(human_effects(model))
    return tables


def rounded(row):
    return {k: (f"{v:.8f}" if abs(v)>1e-12 else "0.00000000")
            if isinstance(v, (float, np.floating)) else v for k, v in row.items()}


def build(destination):
    tables = analysis()
    results, figures = destination / "results", destination / "figures"
    for folder in (results, figures):
        folder.mkdir(exist_ok=True)
    for name, rows in tables.items():
        save(results / (name+".csv"), [rounded(row) for row in rows])
    # Keep the original URL and column names for links from the portfolio.
    aliases = {"primary": "primary", "second": "replication",
               "paired": "within", "cross": "across", "same": "same"}
    estimates = [rounded(dict(model=aliases[r["model"]], comparison=aliases[r["comparison"]],
                              gap_reduction=r["gap_reduction"], lower_95=r["lower_95"],
                              upper_95=r["upper_95"])) for r in tables["comparisons"]]
    save(destination / "study_estimates.csv", estimates)
    draw(figures, tables)
    return tables


if __name__ == "__main__":
    results = build(HERE)
    print("Same request, different runs | reduction in mean absolute gap")
    for row in results["comparisons"]:
        if row["comparison"] == "same":
            print(f"{row['model']:8s} n={row['n']}  {row['gap_reduction']:+.3f} "
                  f"[{number(row['lower_95'])}, {number(row['upper_95'])}]")
    print("Scoring change on 32 matched scenarios | same request")
    for row in results["rescoring"]:
        if row["comparison"] == "same":
            print(f"{row['model']:8s} {row['joint']:+.3f} to {row['single']:+.3f}  "
                  f"change {row['change']:+.3f} [{number(row['lower_95'])}, {number(row['upper_95'])}]")
    print("Rebuilt results/, both plots in figures/ and study_estimates.csv.")
