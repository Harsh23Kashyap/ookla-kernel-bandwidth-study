"""Development-slice baseline: Georgia 2022 Q1, dev seeds only. Writes a new run directory, never overwrites."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import stkr  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PARQUET = os.environ.get("STUDY022_PARQUET", os.path.join(
    PKG, "..", "..", "cache", "study-022", "2022-01-01_performance_mobile_tiles.parquet"))
K_GRID = [5, 10]
H_GRID = [0.1, 0.3, 1.0, 3.0]
C_GRID = [0.03, 0.1, 0.3, 1.0]


def main(run_name, seeds, smooth_test, gp):
    out_dir = os.path.join(PKG, "results", "dev", run_name)
    os.makedirs(out_dir, exist_ok=False)
    df = stkr.load_state(PARQUET, "GA")
    for seed in seeds:
        t0 = time.time()
        r = stkr.run_split(df, "GA", seed, K_GRID, H_GRID, C_GRID, smooth_test, gp=gp)
        r["seconds"] = round(time.time() - t0, 1)
        with open(os.path.join(out_dir, f"seed{seed}.json"), "x") as f:
            json.dump(r, f)
        summ = {reg: {m: {k: round(v, 2) if isinstance(v, float) else v for k, v in r["regions"][reg][m].items()
                          if k not in ("sq_err", "rk")} for m in r["regions"][reg] if m != "n_test"}
                for reg in r["regions"]}
        print(json.dumps({"seed": seed, "n_tiles": len(df), "seconds": r["seconds"], "summary": summ}), flush=True)


if __name__ == "__main__":
    name, smooth, gp = sys.argv[1], sys.argv[2] == "smooth", sys.argv[3] == "gp"
    main(name, [int(s) for s in sys.argv[4].split(",")], smooth, gp)
