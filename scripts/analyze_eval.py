"""Primary endpoint and secondary measures from results/eval, as PROTOCOL.md's analysis plan defines them."""
import json
import math
import os
import sys

from scipy import stats

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLKIT = os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit"))
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402

SEEDS = list(range(1000, 1016))


def load(arm):
    d = os.path.join(PKG, "results", "eval", f"NM-{arm}")
    return {s: json.load(open(os.path.join(d, f"seed{s}.json"))) for s in SEEDS}


def log_ratio(r, region, metric="MSE"):
    reg = r["regions"][region]
    return math.log(reg["STBKR"][metric] / reg["FBKR"][metric])


def tint(xs, level):
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    h = stats.t.ppf(0.5 + level / 2, n - 1) * sd / math.sqrt(n)
    return {"mean": m, "sd": sd, "n": n, f"ci{int(level * 100)}": [m - h, m + h]}


def summarize(vals):
    out = tint(vals, 0.95)
    out["ci90"] = tint(vals, 0.90)["ci90"]
    out["n_negative"] = sum(v < 0 for v in vals)
    out["sign_test_p_one_sided"] = stats.binomtest(out["n_negative"], len(vals), 0.5, alternative="greater").pvalue
    return out


def main():
    prim, mech = load("primary"), load("mechanism")
    Lp = [log_ratio(prim[s], "sparse") for s in SEEDS]
    Lm = [log_ratio(mech[s], "sparse") for s in SEEDS]
    p = summarize(Lp)
    supported = p["mean"] <= -0.10 and p["ci95"][1] < 0
    tie = -0.05 <= p["ci90"][0] and p["ci90"][1] <= 0.05
    verdict = "paper supported" if supported else ("tie" if tie else "inconclusive")
    diff = summarize([a - b for a, b in zip(Lm, Lp)])
    mech_ok = diff["mean"] <= -0.05 and diff["ci95"][1] < 0
    gp_order = {reg: sum(prim[s]["regions"][reg]["GP"]["MSE"] > prim[s]["regions"][reg]["FBKR"]["MSE"]
                         for s in SEEDS if "GP" in prim[s]["regions"][reg]) for reg in ("dense", "sparse")}
    out = {
        "unit": "split (seed); 16 splits of the same 7,472 New Mexico tiles, so intervals measure split-to-split variation",
        "primary_endpoint": {"name": "mean L = log(MSE_STBKR / MSE_FBKR), NM sparse, primary arm",
                             "per_seed": dict(zip(SEEDS, Lp)), **p, "paper_value": math.log(0.773),
                             "target": "mean <= -0.10 and 95% CI upper < 0", "verdict": verdict,
                             "ratio_geomean": math.exp(p["mean"])},
        "mechanism_arm": {"per_seed": dict(zip(SEEDS, Lm)), **summarize(Lm)},
        "mechanism_minus_primary": {**diff, "rule": "mean <= -0.05 and 95% CI upper < 0", "supported": mech_ok},
        "secondary": {
            "dense_L_primary": summarize([log_ratio(prim[s], "dense") for s in SEEDS]),
            "dense_L_mechanism": summarize([log_ratio(mech[s], "dense") for s in SEEDS]),
            "sparse_MAE_L_primary": summarize([log_ratio(prim[s], "sparse", "MAE") for s in SEEDS]),
            "sparse_MNE_L_primary": summarize([log_ratio(prim[s], "sparse", "MNE") for s in SEEDS]),
            "gp_mse_above_fbkr_seeds_of_16": gp_order,
            "chosen": {arm: {s: {reg: {m: [d[s]["regions"][reg][m]["k"], d[s]["regions"][reg][m]["param"]]
                                       for m in ("FBKR", "STBKR")} for reg in ("dense", "sparse")} for s in SEEDS}
                       for arm, d in (("primary", prim), ("mechanism", mech))},
            "seconds_per_split": {arm: [d[s]["seconds"] for s in SEEDS] for arm, d in (("primary", prim), ("mechanism", mech))},
        },
    }
    with integrity.open_new(os.path.join(PKG, "results", "extension-analysis.json")) as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps({"primary": {k: p[k] for k in ("mean", "ci95", "n_negative")}, "verdict": verdict,
                      "mechanism_diff": {k: diff[k] for k in ("mean", "ci95")}, "mechanism_supported": mech_ok,
                      "gp_above_fbkr": gp_order}, indent=1))


if __name__ == "__main__":
    main()
