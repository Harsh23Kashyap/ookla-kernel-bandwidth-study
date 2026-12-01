"""Check an exported split pair against the site's data.json: provenance, claim ids, and every value recomputed."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    exp = json.load(open(path))
    data_path = next(p for p in DATA_CANDIDATES if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version does not match")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    arm, region = exp.get("arm"), exp.get("region")
    if arm not in ("primary", "mechanism") or region not in ("sparse", "dense"):
        problems.append("arm or region not recognised")
        rows = []
    else:
        rows = exp.get("splits", [])
    if len(rows) != 2:
        problems.append("expected 2 splits")
    by_seed = {s["seed"]: s for s in data["splits"]}
    for row in rows:
        src = by_seed.get(row.get("seed"))
        if not src:
            problems.append(f"seed {row.get('seed')} not in data.json")
            continue
        r = src[arm][region]
        if row["source"] != src[arm]["source"] or row["n_test"] != r["n_test"]:
            problems.append(f"seed {row['seed']}: source or n_test differs")
        if row["FBKR_MSE"] != r["FBKR"]["MSE"] or row["STBKR_MSE"] != r["STBKR"]["MSE"]:
            problems.append(f"seed {row['seed']}: MSE differs")
        if not math.isclose(row["L"], math.log(row["STBKR_MSE"] / row["FBKR_MSE"]), rel_tol=1e-12, abs_tol=1e-12):
            problems.append(f"seed {row['seed']}: L does not equal log(STBKR_MSE / FBKR_MSE)")
    if len(rows) == 2 and not math.isclose(exp.get("L_difference", float("nan")), rows[0]["L"] - rows[1]["L"], rel_tol=1e-12, abs_tol=1e-12):
        problems.append("L_difference does not match")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
