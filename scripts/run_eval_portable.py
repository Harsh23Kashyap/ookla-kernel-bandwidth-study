"""Portable copy of the sealed runner scripts/run_eval.py (AMENDMENT-1.md): only the toolkit and parquet paths changed. Refuses to start if the seal is broken and refuses to overwrite any result."""
import json
import os
import sys
import time

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))
import stkr  # noqa: E402
from prt import integrity  # noqa: E402

PARQUET = os.environ.get("STUDY022_PARQUET", os.path.join(
    PKG, "..", "..", "cache", "study-022", "2022-01-01_performance_mobile_tiles.parquet"))
PARQUET_SHA256 = "2a1981a5954e2d9d521e40f21ef91fc059076195c6da39cc03732bf6c6b84310"
SEEDS = list(range(1000, 1016))
H_GRID = [0.1, 0.3, 1.0, 3.0]
C_GRID = [0.03, 0.1, 0.3, 1.0]
ARMS = {"primary": {"k_grid": [5, 10], "gp": True}, "mechanism": {"k_grid": [50], "gp": False}}


def preflight(pkg=PKG, parquet=PARQUET):
    problems = integrity.check_seal(pkg)
    if problems:
        raise SystemExit(f"seal broken: {problems}")
    if integrity.sha256_file(parquet) != PARQUET_SHA256:
        raise SystemExit("input parquet hash differs from PROTOCOL.md")


def run(state, arm, out_root=None, seeds=SEEDS):
    out_dir = os.path.join(out_root or os.path.join(PKG, "results", "eval"), f"{state}-{arm}")
    os.makedirs(out_dir, exist_ok=False)
    df = stkr.load_state(PARQUET, state)
    cfg = ARMS[arm]
    for seed in seeds:
        t0 = time.time()
        r = stkr.run_split(df, state, seed, cfg["k_grid"], H_GRID, C_GRID, smooth_test=True, gp=cfg["gp"])
        r["seconds"] = round(time.time() - t0, 1)
        with integrity.open_new(os.path.join(out_dir, f"seed{seed}.json")) as f:
            json.dump(r, f)
        integrity.append_progress(os.path.join(out_dir, "progress.jsonl"),
                                  {"seed": seed, "seconds": r["seconds"], "n_tiles": len(df)})


if __name__ == "__main__":
    preflight()
    run(sys.argv[1], sys.argv[2])
