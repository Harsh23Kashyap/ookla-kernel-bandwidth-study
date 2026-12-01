# validate

`validate_eval.py`: standard library only, imports nothing from src/ or scripts/. Recomputes MSE, MAE, MNE, L, intervals, sign tests and verdicts from the saved squared errors in results/eval/, checks receipts and the seal, and rejects 5 planted corruptions. Writes results/eval-validation.json and refuses to overwrite it; run it on a copy to repeat (see codex-tasks.json).
