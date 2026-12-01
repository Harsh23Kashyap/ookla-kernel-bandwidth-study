"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ARMS = {"primary": "results/eval/NM-primary", "mechanism": "results/eval/NM-mechanism"}
SEEDS = list(range(1000, 1016))
METHODS = ("GP", "FBKR", "STBKR")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def region_view(reg):
    out = {"n_test": reg["n_test"]}
    for m in METHODS:
        if m not in reg:
            continue
        r = reg[m]
        out[m] = {key: r[key] for key in ("MSE", "MAE", "MNE", "n") if key in r}
        if "k" in r:
            out[m]["k"] = r["k"]
            out[m]["param"] = r["param"]
    out["L"] = math.log(reg["STBKR"]["MSE"] / reg["FBKR"]["MSE"])
    out["stbkr_lower_tiles"] = sum(1 for a, b in zip(reg["STBKR"]["sq_err"], reg["FBKR"]["sq_err"]) if a < b)
    return out


def build_splits(validated):
    splits = []
    for seed in SEEDS:
        entry = {"seed": seed}
        for arm, folder in ARMS.items():
            rel = f"{folder}/seed{seed}.json"
            assert rel in validated, f"{rel} is not a validated input"
            rec = json.load(open(os.path.join(PKG, rel)))
            entry[arm] = {"source": rel, "n_train": rec["n_train"], "n_test": rec["n_test"],
                          "sparse": region_view(rec["regions"]["sparse"]), "dense": region_view(rec["regions"]["dense"])}
        splits.append(entry)
    return splits


def build_summary():
    a = json.load(open(os.path.join(PKG, "results", "extension-analysis.json")))
    pick = lambda d: {k: d[k] for k in ("mean", "ci95", "n", "n_negative")}
    return {"primary": {**pick(a["primary_endpoint"]), "paper_value": a["primary_endpoint"]["paper_value"], "verdict": a["primary_endpoint"]["verdict"]},
            "mechanism": pick(a["mechanism_arm"])}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    validated = set()
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
            validated.add(rel)
    assert "results/extension-analysis.json" in validated
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "summary": build_summary(), "splits": build_splits(validated)}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
