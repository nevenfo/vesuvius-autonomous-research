"""EXP-037 C1 — détection indépendante par glyphe (README §2). Déterministe (graine 0).

Usage : python -I boxes.py <work_dir>  → écrit experiments/EXP-037/c1.json
r = Pearson(reader-v2-LO boîte glyphe, reader-v4 boîte glyphe) ; nul = Pearson(reader-v2-LO boîte aléatoire,
reader-v4 boîte glyphe) sur 500 boîtes (≥ 95 % valides, centre à ≥ 1000 px des boîtes scellées du segment).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import tifffile

HERE = Path(__file__).resolve().parent
B = 640
N_NULL = 500


def load(p: Path) -> np.ndarray:
    a = np.squeeze(tifffile.imread(p)).astype(np.float32)
    return a[..., 0] if a.ndim == 3 else a


def box(a: np.ndarray, cy: int, cx: int) -> np.ndarray:
    return a[cy - B // 2: cy + B // 2, cx - B // 2: cx + B // 2]


def pearson(x: np.ndarray, y: np.ndarray) -> float:
    x, y = x.ravel() - x.mean(), y.ravel() - y.mean()
    return float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-12))


def main(work: Path) -> None:
    sealed = json.loads((HERE / "sealed_ids.json").read_text(encoding="utf-8"))["glyphs"]
    rng = np.random.default_rng(0)
    out = []
    cache = {}
    for g in sealed:
        seg = g["segment"]
        if seg not in cache:
            lo = load(work / "runs/EXP-037" / seg / "pred_lo.tif")
            v4 = load(work / "refs/official/PHerc1447" / seg / "reader-v4.tif")
            assert lo.shape == v4.shape, (seg, lo.shape, v4.shape)
            cache[seg] = (lo, v4, (lo > 0) & (v4 > 0))
        lo, v4, valid = cache[seg]
        cy, cx = g["cy"], g["cx"]
        bv4 = box(v4, cy, cx)
        r = pearson(box(lo, cy, cx), bv4)
        centers = [(s["cy"], s["cx"]) for s in sealed if s["segment"] == seg]
        null, tries = [], 0
        while len(null) < N_NULL and tries < 200000:
            tries += 1
            y = int(rng.integers(B // 2, lo.shape[0] - B // 2))
            x = int(rng.integers(B // 2, lo.shape[1] - B // 2))
            if min(np.hypot(y - a, x - b) for a, b in centers) < 1000:
                continue
            if box(valid, y, x).mean() < 0.95:
                continue
            null.append(pearson(box(lo, y, x), bv4))
        q99 = float(np.quantile(null, 0.99))
        row = {"id": g["id"], "segment": seg, "r": round(r, 4), "null_q99": round(q99, 4), "null_n": len(null),
               "null_max": round(float(np.max(null)), 4), "C1": bool(r >= q99)}
        out.append(row)
        print(row, flush=True)
    (HERE / "c1.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
