"""AMENDMENT-1 check: run seed 1000 of the primary arm with scripts/run_eval_portable.py into results/amendment-1/eval/
and compare every field except seconds with results/eval/NM-primary/seed1000.json (relative 1e-9, integers and strings exact)."""
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_eval_portable  # noqa: E402
from prt import integrity  # noqa: E402


def compare(a, b, path, diffs, counter):
    if isinstance(a, dict):
        if set(a) != set(b):
            diffs.append(f"{path}: keys differ")
            return
        for k in a:
            if k != "seconds":
                compare(a[k], b[k], f"{path}.{k}", diffs, counter)
    elif isinstance(a, list):
        if len(a) != len(b):
            diffs.append(f"{path}: length {len(a)} vs {len(b)}")
            return
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{path}[{i}]", diffs, counter)
    elif isinstance(a, float) or isinstance(b, float):
        counter[0] += 1
        if not math.isclose(a, b, rel_tol=1e-9, abs_tol=0.0) and not (a == b):
            diffs.append(f"{path}: {a!r} vs {b!r}")
    else:
        counter[0] += 1
        if a != b:
            diffs.append(f"{path}: {a!r} vs {b!r}")


if __name__ == "__main__":
    run_eval_portable.preflight()
    out_root = os.path.join(PKG, "results", "amendment-1", "eval")
    os.makedirs(out_root, exist_ok=True)
    run_eval_portable.run("NM", "primary", out_root=out_root, seeds=[1000])
    new = json.load(open(os.path.join(out_root, "NM-primary", "seed1000.json")))
    old = json.load(open(os.path.join(PKG, "results", "eval", "NM-primary", "seed1000.json")))
    diffs, counter = [], [0]
    compare(old, new, "seed1000", diffs, counter)
    record = {
        "label": "AMENDMENT-1 portable runner check",
        "runner": "scripts/run_eval_portable.py",
        "runner_sha256": integrity.sha256_file(os.path.join(PKG, "scripts", "run_eval_portable.py")),
        "compared": "results/eval/NM-primary/seed1000.json vs results/amendment-1/eval/NM-primary/seed1000.json",
        "excluded_fields": ["seconds"],
        "tolerances": {"floats": "relative 1e-9", "integers and strings": "exact"},
        "leaf_values_compared": counter[0],
        "differences": diffs[:20],
        "n_differences": len(diffs),
        "matched": not diffs,
    }
    with integrity.open_new(os.path.join(PKG, "results", "amendment-1", "check.json")) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print("matched", record["matched"], "leaf values", counter[0], "differences", len(diffs), flush=True)
    sys.exit(0 if record["matched"] else 1)
