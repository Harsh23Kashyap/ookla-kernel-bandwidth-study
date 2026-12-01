"""Clean rerun of both sealed arms into results/rerun/eval/, run with bytecode and user site off."""
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_eval  # noqa: E402

if __name__ == "__main__":
    run_eval.preflight()
    out_root = os.path.join(PKG, "results", "rerun", "eval")
    os.makedirs(out_root, exist_ok=True)
    for arm in ("primary", "mechanism"):
        run_eval.run("NM", arm, out_root=out_root)
        print(arm, "done", flush=True)
