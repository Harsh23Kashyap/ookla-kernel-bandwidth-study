import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import stkr  # noqa: E402


def test_constant_target_is_returned():
    rng = np.random.default_rng(0)
    X = rng.uniform(0, 10, (200, 2))
    y = np.full(200, 7.0)
    for kw in ({"h": 0.5}, {"c": 0.5}):
        p, _ = stkr.kernel_predict(X, y, X[:20] + 0.01, 5, **kw)
        assert np.allclose(p, 7.0)


def test_wide_bandwidth_gives_neighbor_mean():
    X = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [5.0, 5.0]])
    y = np.array([1.0, 2.0, 3.0, 100.0])
    p, rk = stkr.kernel_predict(X, y, np.array([[0.1, 0.1]]), 3, c=1e6)
    assert p[0] == pytest.approx(2.0)
    assert rk[0] == pytest.approx(np.hypot(0.1, 0.9))


def test_tiny_bandwidth_gives_nearest_neighbor():
    X = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    y = np.array([1.0, 2.0, 3.0])
    p, _ = stkr.kernel_predict(X, y, np.array([[0.9, 0.0]]), 3, h=1e-4)
    assert p[0] == pytest.approx(2.0)


def test_dense_mask_threshold():
    cells = np.array([0] * 10 + [1] * 2 + [2] * 3)
    m = stkr.dense_mask(cells)
    assert m[:10].all() and not m[10:].any()


def test_metrics():
    r = stkr.metrics(np.array([0.0, 2.0]), np.array([1.0, 0.0]))
    assert r == {"MAE": 1.5, "MSE": 2.5, "MNE": 2.0, "n": 2}


def test_runner_refuses_broken_seal(tmp_path):
    import run_eval
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal broken"):
        run_eval.preflight(pkg=str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    import run_eval
    (tmp_path / "NM-primary").mkdir()
    with pytest.raises(FileExistsError):
        run_eval.run("NM", "primary", out_root=str(tmp_path), seeds=[])
