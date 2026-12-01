"""Runs both sealed arms of scripts/run_eval.py, one gzip receipt per arm call, then writes results/extension-run.json."""
import json
import os
import sys
import time

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLKIT = os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit"))
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RUNNER = os.path.join(PKG, "scripts", "run_eval.py")
PARQUET = os.environ.get("STUDY022_PARQUET", os.path.join(
    PKG, "..", "..", "cache", "study-022", "2022-01-01_performance_mobile_tiles.parquet"))
ARMS = ["primary", "mechanism"]


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        raise SystemExit(f"seal broken: {problems}")
    rdir = os.path.join(PKG, "results", "receipts")
    os.makedirs(rdir, exist_ok=True)
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    exit_code, receipts, outputs = 0, 0, []
    for arm in ARMS:
        rel_receipt = f"results/receipts/NM-{arm}.json.gz"
        rec = integrity.run_with_receipt([PY, RUNNER, "NM", arm], os.path.join(PKG, rel_receipt),
                                         cwd=PKG, timeout=3600, inputs=[RUNNER, PARQUET])
        receipts += 1
        outputs.append(rel_receipt)
        out_dir = f"results/eval/NM-{arm}"
        if os.path.isdir(os.path.join(PKG, out_dir)):
            outputs += sorted(f"{out_dir}/{f}" for f in os.listdir(os.path.join(PKG, out_dir)))
        print(arm, "returncode", rec["returncode"], "seconds", rec["seconds"], flush=True)
        if rec["returncode"] != 0:
            exit_code = rec["returncode"] if rec["returncode"] is not None else -1
            break
    record = {"ran": True, "command": "cd " + os.path.abspath(TOOLKIT) + " && python3 -m prt heavy -- python3 " + os.path.abspath(__file__),
              "started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
              "exit_code": exit_code, "outputs": outputs, "receipts": receipts}
    if exit_code != 0:
        record["failure_kept"] = True
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
