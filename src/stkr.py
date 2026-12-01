"""Separately implemented GP, FBKR and STBKR for arXiv 2311.05641v1 (no code was released)."""
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.spatial import cKDTree
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel

BBOX = {"GA": (-85.605, -80.839, 30.356, 35.001), "NM": (-109.050, -103.002, 31.332, 37.000)}
GRID = 15


def load_state(parquet, state):
    x0, x1, y0, y1 = BBOX[state]
    t = pq.read_table(parquet, columns=["quadkey", "tile_x", "tile_y", "avg_d_kbps", "avg_u_kbps", "tests"],
                      filters=[("tile_x", ">=", x0), ("tile_x", "<=", x1), ("tile_y", ">=", y0), ("tile_y", "<=", y1)])
    df = t.to_pandas().sort_values("quadkey").reset_index(drop=True)
    # Score is not defined in the paper; we use mean download speed in Mbps.
    df["score"] = df["avg_d_kbps"] / 1000.0
    lat0 = np.deg2rad((y0 + y1) / 2)
    df["x_km"] = (df["tile_x"] - x0) * 111.32 * np.cos(lat0)
    df["y_km"] = (df["tile_y"] - y0) * 110.574
    return df


def grid_cells(df, state):
    x0, x1, y0, y1 = BBOX[state]
    gx = np.clip(((df["tile_x"] - x0) / (x1 - x0) * GRID).astype(int), 0, GRID - 1)
    gy = np.clip(((df["tile_y"] - y0) / (y1 - y0) * GRID).astype(int), 0, GRID - 1)
    return (gy * GRID + gx).to_numpy()


def dense_mask(cells):
    """A tile is dense when its 15 x 15 cell holds more tiles than the mean over non-empty cells."""
    counts = np.bincount(cells, minlength=GRID * GRID)
    mean = counts[counts > 0].mean()
    return counts[cells] > mean


def knn_smooth(X, y, k, tree=None):
    tree = tree or cKDTree(X)
    _, idx = tree.query(X, k=k)
    return y[idx].mean(axis=1)


def kernel_predict(Xtr, ytr, Xte, k, h=None, c=None, tree=None):
    """Gaussian Nadaraya-Watson over the k nearest training points; fixed h, or h(x) = c R_k(x)^2 when c is given."""
    tree = tree or cKDTree(Xtr)
    d, idx = tree.query(Xte, k=k)
    d = d.reshape(len(Xte), -1)
    idx = idx.reshape(len(Xte), -1)
    bw = c * d[:, -1:] ** 2 if c is not None else np.full((len(Xte), 1), h)
    bw = np.maximum(bw, 1e-9)
    logw = -0.5 * (d / bw) ** 2
    logw -= logw.max(axis=1, keepdims=True)
    w = np.exp(logw)
    return (w * ytr[idx]).sum(axis=1) / w.sum(axis=1), d[:, -1]


def gp_fit_predict(Xtr, ytr, cells_tr, Xte, frac, rng):
    pick = []
    for cell in np.unique(cells_tr):
        members = np.flatnonzero(cells_tr == cell)
        n = max(1, int(round(frac * len(members))))
        pick.append(rng.choice(members, size=n, replace=False))
    pick = np.concatenate(pick)
    kern = ConstantKernel(1.0) * RBF(length_scale=[10.0, 10.0]) + WhiteKernel(0.1)
    gp = GaussianProcessRegressor(kernel=kern, normalize_y=True, random_state=0)
    gp.fit(Xtr[pick], ytr[pick])
    return gp.predict(Xte), len(pick)


def metrics(y, p):
    e = np.abs(y - p)
    return {"MAE": float(e.mean()), "MSE": float((e ** 2).mean()), "MNE": float(e.max()), "n": int(len(y))}


def cv_choose(X, y, k_grid, param_grid, kind, folds, rng, ks):
    """5-fold CV on training tiles of one region; returns (k, param) with lowest mean MSE."""
    order = rng.permutation(len(X))
    parts = np.array_split(order, folds)
    best = None
    for k in k_grid:
        for p in param_grid:
            mse = []
            for f in range(folds):
                te = parts[f]
                tr = np.concatenate([parts[g] for g in range(folds) if g != f])
                ys = knn_smooth(X[tr], y[tr], ks)
                kw = {"c": p} if kind == "STBKR" else {"h": p}
                pred, _ = kernel_predict(X[tr], ys, X[te], k, **kw)
                yt = knn_smooth_against(X[tr], y[tr], X[te], y[te], ks)
                mse.append(np.mean((yt - pred) ** 2))
            m = float(np.mean(mse))
            if best is None or m < best[0]:
                best = (m, k, p)
    return best[1], best[2]


def knn_smooth_against(Xtr, ytr, Xte, yte, k):
    """Test targets averaged with their k-1 nearest training neighbors (the paper's 'test data after data averaging')."""
    _, idx = cKDTree(Xtr).query(Xte, k=k - 1) if k > 1 else (None, None)
    if k <= 1:
        return yte
    idx = idx.reshape(len(Xte), -1)
    return (yte + ytr[idx].sum(axis=1)) / k


def run_split(df, state, seed, k_grid, h_grid, c_grid, smooth_test, ks=5, gp=True, folds=5):
    """One 80/20 split. Targets are smoothed with a fixed ks for every method so all methods face the same targets."""
    rng = np.random.default_rng(seed)
    X = df[["x_km", "y_km"]].to_numpy()
    y = df["score"].to_numpy()
    cells = grid_cells(df, state)
    dense = dense_mask(cells)
    perm = rng.permutation(len(df))
    ntr = int(0.8 * len(df))
    tr, te = perm[:ntr], perm[ntr:]
    out = {"state": state, "seed": seed, "n_train": int(len(tr)), "n_test": int(len(te)), "ks": ks,
           "smooth_test": smooth_test, "regions": {}}
    gp_pred = None
    if gp:
        gp_pred, n_gp = gp_fit_predict(X[tr], y[tr], cells[tr], X[te], 0.10, rng)
        out["gp_train_points"] = int(n_gp)
    for region, rmask in (("dense", dense), ("sparse", ~dense)):
        rtr = tr[rmask[tr]]
        rte_sel = rmask[te]
        rte = te[rte_sel]
        ys = knn_smooth(X[rtr], y[rtr], ks)
        yt = knn_smooth_against(X[rtr], y[rtr], X[rte], y[rte], ks) if smooth_test else y[rte]
        res = {"n_test": int(len(rte))}
        for kind, grid in (("FBKR", h_grid), ("STBKR", c_grid)):
            k, p = cv_choose(X[rtr], y[rtr], k_grid, grid, kind, folds, np.random.default_rng(seed + 1), ks)
            kw = {"c": p} if kind == "STBKR" else {"h": p}
            pred, rk = kernel_predict(X[rtr], ys, X[rte], k, **kw)
            res[kind] = {"k": int(k), "param": float(p), **metrics(yt, pred), "sq_err": ((yt - pred) ** 2).tolist(),
                         "rk": rk.tolist()}
        if gp_pred is not None:
            res["GP"] = metrics(yt, gp_pred[rte_sel])
        out["regions"][region] = res
    return out
