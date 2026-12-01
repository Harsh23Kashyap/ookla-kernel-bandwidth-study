"""Separately implemented validator for the NM evaluation.

Reads only raw per-seed outputs, the receipts, freeze.json and the reported analysis.
Metric definitions follow the paper: MAE = mean |e|, MSE = mean e^2, MNE = max |e|.
Endpoint definition follows PROTOCOL.md: L = log(MSE_STBKR / MSE_FBKR), sparse region, primary arm.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SEEDS = list(range(1000, 1016))
ARMS = ("primary", "mechanism")
N_TILES = 7472
H_GRID = {0.1, 0.3, 1.0, 3.0}
C_GRID = {0.03, 0.1, 0.3, 1.0}
K_GRID = {"primary": {5, 10}, "mechanism": {50}}
PARQUET_SHA = "2a1981a5954e2d9d521e40f21ef91fc059076195c6da39cc03732bf6c6b84310"
# Student t quantiles for 15 degrees of freedom (standard tables).
T975_15 = 2.131449545559323
T950_15 = 1.7530503556925547
REL = 1e-9


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def close(a, b, rel=REL):
    return abs(a - b) <= rel * max(abs(a), abs(b), 1e-300)


def summary(xs):
    n = len(xs)
    mean = sum(xs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / (n - 1))
    se = sd / math.sqrt(n)
    n_neg = sum(1 for x in xs if x < 0)
    p = sum(math.comb(n, j) for j in range(n_neg, n + 1)) / 2 ** n
    return {"mean": mean, "sd": sd, "n": n, "ci95": [mean - T975_15 * se, mean + T975_15 * se],
            "ci90": [mean - T950_15 * se, mean + T950_15 * se], "n_negative": n_neg, "sign_test_p_one_sided": p}


def load_raw(root):
    raw = {}
    for arm in ARMS:
        for s in SEEDS:
            with open(os.path.join(root, f"NM-{arm}", f"seed{s}.json")) as f:
                raw[(arm, s)] = json.load(f)
    return raw


def check(raw, reported):
    """Return a list of (name, ok, detail). Any False means rejection."""
    out = []

    def add(name, ok, detail=""):
        out.append((name, bool(ok), detail))

    L = {arm: {} for arm in ARMS}
    dense_L = {arm: {} for arm in ARMS}
    mae_L, mne_L = {}, {}
    gp_above = {"dense": 0, "sparse": 0}
    bad = []
    for (arm, s), d in raw.items():
        tag = f"{arm}/{s}"
        if d.get("seed") != s or d.get("state") != "NM":
            bad.append(f"{tag}: seed or state field does not match file name")
        if d["n_train"] + d["n_test"] != N_TILES or d["n_test"] != math.ceil(0.2 * N_TILES):
            bad.append(f"{tag}: split sizes {d['n_train']}+{d['n_test']} not an 80/20 split of {N_TILES}")
        regs = d["regions"]
        if regs["dense"]["n_test"] + regs["sparse"]["n_test"] != d["n_test"]:
            bad.append(f"{tag}: dense + sparse test tiles != n_test")
        mse = {}
        for rname, reg in regs.items():
            for meth in ("FBKR", "STBKR"):
                m = reg[meth]
                e2 = m["sq_err"]
                if len(e2) != reg["n_test"] or m["n"] != reg["n_test"] or len(m["rk"]) != reg["n_test"]:
                    bad.append(f"{tag} {rname} {meth}: membership size differs from n_test")
                    continue
                if any(x < 0 for x in e2):
                    bad.append(f"{tag} {rname} {meth}: negative squared error")
                    continue
                r_mse = sum(e2) / len(e2)
                r_mae = sum(math.sqrt(x) for x in e2) / len(e2)
                r_mne = math.sqrt(max(e2))
                for key, val in (("MSE", r_mse), ("MAE", r_mae), ("MNE", r_mne)):
                    if not close(val, m[key], 1e-7):
                        bad.append(f"{tag} {rname} {meth}: recomputed {key} {val} != stored {m[key]}")
                grid = H_GRID if meth == "FBKR" else C_GRID
                if m["param"] not in grid or m["k"] not in K_GRID[arm]:
                    bad.append(f"{tag} {rname} {meth}: chosen (k, param) = ({m['k']}, {m['param']}) outside its grid")
                mse[(rname, meth)] = (r_mse, r_mae, r_mne)
            if reg["FBKR"]["k"] == reg["STBKR"]["k"] and reg["FBKR"]["rk"] != reg["STBKR"]["rk"]:
                bad.append(f"{tag} {rname}: same k but different neighbor radii, so test membership or order differs")
            if arm == "primary" and "GP" in reg and reg["GP"]["MSE"] > reg["FBKR"]["MSE"]:
                gp_above[rname] += 1
        if len(mse) < 4:
            continue
        L[arm][s] = math.log(mse[("sparse", "STBKR")][0] / mse[("sparse", "FBKR")][0])
        dense_L[arm][s] = math.log(mse[("dense", "STBKR")][0] / mse[("dense", "FBKR")][0])
        if arm == "primary":
            mae_L[s] = math.log(mse[("sparse", "STBKR")][1] / mse[("sparse", "FBKR")][1])
            mne_L[s] = math.log(mse[("sparse", "STBKR")][2] / mse[("sparse", "FBKR")][2])
    add("raw identities (split sizes, region membership, MSE/MAE/MNE from sq_err, grids, seed fields)", not bad,
        "; ".join(bad[:5]) + (f" (+{len(bad) - 5} more)" if len(bad) > 5 else ""))
    if bad:
        return out, None

    pe = reported["primary_endpoint"]
    rep_seed = {int(k): v for k, v in pe["per_seed"].items()}
    diffs = [s for s in SEEDS if not close(L["primary"][s], rep_seed[s])]
    add("per-seed primary L matches reported (16 of 16)", not diffs, f"mismatched seeds: {diffs}")
    mech_seed = {int(k): v for k, v in reported["mechanism_arm"]["per_seed"].items()}
    diffs = [s for s in SEEDS if not close(L["mechanism"][s], mech_seed[s])]
    add("per-seed mechanism L matches reported (16 of 16)", not diffs, f"mismatched seeds: {diffs}")

    prim = summary([L["primary"][s] for s in SEEDS])
    mech = summary([L["mechanism"][s] for s in SEEDS])
    diff = summary([L["mechanism"][s] - L["primary"][s] for s in SEEDS])
    sec = {"dense_L_primary": summary([dense_L["primary"][s] for s in SEEDS]),
           "dense_L_mechanism": summary([dense_L["mechanism"][s] for s in SEEDS]),
           "sparse_MAE_L_primary": summary([mae_L[s] for s in SEEDS]),
           "sparse_MNE_L_primary": summary([mne_L[s] for s in SEEDS])}

    def same(a, b):
        keys = ("mean", "sd", "n_negative", "sign_test_p_one_sided")
        return all(close(a[k], b[k], 1e-8) for k in keys) and all(
            close(x, y, 1e-8) for k in ("ci95", "ci90") for x, y in zip(a[k], b[k]))

    add("primary endpoint mean, SD, 95% and 90% CI, sign count and p match reported", same(prim, pe),
        f"recomputed mean {prim['mean']:.6f}, CI95 {prim['ci95'][0]:.4f} to {prim['ci95'][1]:.4f}, {prim['n_negative']} of 16 negative")
    add("mechanism arm summary matches reported", same(mech, reported["mechanism_arm"]))
    add("paired mechanism minus primary summary matches reported", same(diff, reported["mechanism_minus_primary"]))
    for k, v in sec.items():
        add(f"secondary {k} matches reported", same(v, reported["secondary"][k]))
    add("GP MSE above FBKR counts match reported", gp_above == reported["secondary"]["gp_mse_above_fbkr_seeds_of_16"],
        f"recomputed {gp_above}")
    ratio = math.exp(prim["mean"])
    add("geometric mean ratio = exp(mean L)", close(ratio, pe["ratio_geomean"], 1e-8), f"{ratio:.6f}")
    paper = math.log(0.773)
    unrounded = math.log(24624.49 / 31870.79)
    add("paper value = log(0.773) as PROTOCOL.md defines it", close(paper, pe["paper_value"], 1e-8),
        f"{paper:.6f}; unrounded Table 6 ratio gives {unrounded:.6f}, a difference of {abs(paper - unrounded):.6f}")
    supported = prim["mean"] <= -0.10 and prim["ci95"][1] < 0
    tie = -0.05 < prim["ci90"][0] and prim["ci90"][1] < 0.05
    verdict = "paper supported" if supported else ("tie" if tie else "inconclusive")
    add("verdict follows PROTOCOL.md rules", verdict == pe["verdict"], f"recomputed {verdict}")
    mech_ok = diff["mean"] <= -0.05 and diff["ci95"][1] < 0
    add("mechanism rule follows PROTOCOL.md", mech_ok == reported["mechanism_minus_primary"]["supported"],
        f"recomputed supported={mech_ok}")
    return out, {"primary_endpoint": prim["mean"], "primary_ci95": prim["ci95"], "primary_n_negative": prim["n_negative"],
                 "mechanism_mean_L": mech["mean"], "mechanism_minus_primary": diff["mean"], "verdict": verdict}


def corruptions(raw):
    def reorder(r):
        r = copy.deepcopy(r)
        r[("primary", 1000)], r[("primary", 1001)] = r[("primary", 1001)], r[("primary", 1000)]
        r[("primary", 1000)]["seed"], r[("primary", 1001)]["seed"] = 1000, 1001
        return r

    def score_change(r):
        r = copy.deepcopy(r)
        e = r[("primary", 1003)]["regions"]["sparse"]["STBKR"]["sq_err"]
        e[7] *= 1.5
        return r

    def membership(r):
        r = copy.deepcopy(r)
        reg = r[("primary", 1005)]["regions"]["sparse"]
        for meth in ("FBKR", "STBKR"):
            reg[meth]["sq_err"].pop(0)
            reg[meth]["rk"].pop(0)
            reg[meth]["n"] -= 1
        reg["n_test"] -= 1
        return r

    def label_flip(r):
        r = copy.deepcopy(r)
        reg = r[("primary", 1008)]["regions"]["sparse"]
        reg["FBKR"], reg["STBKR"] = reg["STBKR"], reg["FBKR"]
        return r

    def label_flip_values_only(r):
        r = copy.deepcopy(r)
        reg = r[("primary", 1010)]["regions"]["sparse"]
        for key in ("sq_err", "MAE", "MSE", "MNE"):
            reg["FBKR"][key], reg["STBKR"][key] = reg["STBKR"][key], reg["FBKR"][key]
        return r

    return [("reorder: swap the outputs of seeds 1000 and 1001, seed fields relabelled", reorder),
            ("score change: one sparse STBKR squared error times 1.5 (seed 1003)", score_change),
            ("membership change: drop one sparse test tile from both methods (seed 1005)", membership),
            ("label flip: swap FBKR and STBKR blocks in sparse region (seed 1008)", label_flip),
            ("label flip: swap error values only, keep chosen params (seed 1010)", label_flip_values_only)]


def main():
    eval_root = os.path.join(PKG, "results", "eval")
    reported_path = os.path.join(PKG, "results", "extension-analysis.json")
    with open(reported_path) as f:
        reported = json.load(f)
    raw = load_raw(eval_root)
    inputs = {os.path.relpath(reported_path, PKG): sha(reported_path)}
    for arm in ARMS:
        for s in SEEDS:
            p = os.path.join(eval_root, f"NM-{arm}", f"seed{s}.json")
            inputs[os.path.relpath(p, PKG)] = sha(p)

    checks = []
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        freeze = json.load(f)["files"]
    for arm in ARMS:
        rp = os.path.join(PKG, "results", "receipts", f"NM-{arm}.json.gz")
        rec = json.load(gzip.open(rp))
        inputs[os.path.relpath(rp, PKG)] = sha(rp)
        hashes = {os.path.basename(k): v for k, v in rec["input_sha256"].items()}
        ok = (rec["returncode"] == 0 and hashes.get("run_eval.py") == freeze["scripts/run_eval.py"]
              and hashes.get("2022-01-01_performance_mobile_tiles.parquet") == PARQUET_SHA and rec["cmd"][-1] == arm)
        checks.append((f"receipt {arm}: exit 0, sealed runner hash, PROTOCOL parquet hash, arm name", ok, ""))
        with open(os.path.join(eval_root, f"NM-{arm}", "progress.jsonl")) as f:
            prog = [json.loads(line) for line in f if line.strip()]
        checks.append((f"progress {arm}: seeds 1000 to 1015 once each, 7,472 tiles",
                       [p["seed"] for p in prog] == SEEDS and all(p["n_tiles"] == N_TILES for p in prog), f"{len(prog)} lines"))
    sealed_now = {k: sha(os.path.join(PKG, k)) == v for k, v in freeze.items()}
    checks.append(("seal intact (sha256 of every sealed file)", all(sealed_now.values()),
                   f"{sum(sealed_now.values())} of {len(sealed_now)} unchanged"))

    main_checks, recomputed = check(raw, reported)
    checks += main_checks
    ctests = []
    for name, fn in corruptions(raw):
        res, _ = check(fn(raw), reported)
        failed = [c[0] for c in res if not c[1]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:3]})
    passed = all(c[1] for c in checks) and recomputed is not None
    out = {"validator": "validate/validate_eval.py", "label": "separately implemented local validation",
           "scope": "Recomputes MSE, MAE, MNE per method and region from saved squared errors, L, intervals, sign tests, "
                    "verdicts and counts. Does not check the GP fit, the score definition, the data window or the model code.",
           "inputs": inputs, "passed": passed,
           "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
           "corruption_tests": ctests, "recomputed": recomputed}
    dest = os.path.join(PKG, "results", "eval-validation.json")
    with open(dest, "x") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("passed", passed, "checks", sum(c[1] for c in checks), "of", len(checks),
          "corruptions rejected", sum(t["rejected"] for t in ctests), "of", len(ctests))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
