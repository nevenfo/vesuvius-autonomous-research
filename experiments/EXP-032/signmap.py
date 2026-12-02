"""EXP-032 — orientation locale : axe par tranche (centroïde prédiction m7 ∧ CT érodé, niveau 3) et cartes de signe par
blocs (définitions figées du README §4). Déterministe (rng 0).

Usage : python signmap.py <run031_dir> <out4_seg> <cache_0841_dir> <private_out_dir> <results.json>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import tifffile
import zarr
from scipy import ndimage as ndi

S3 = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com"
PRED = f"{S3}/PHerc1218/representations/predictions/surfaces/20250521120456-surface-20260413222639-surface-m7-L0-th0.2.zarr"
CT = f"{S3}/PHerc1218/volumes/20250521120456-8.640um-1.2m-116keV-masked.zarr"
VOL0841 = f"{S3}/PHerc0841/volumes/20250821151531-9.366um-1.2m-113keV-masked.zarr"
FIXED_1218 = (4252.0, 3943.0)  # (cy, cx) EXP-031
SEG0841 = ["20260220213127-w00", "20260220214732-auto_grown_20260220144552896", "20260221022814-auto_grown_20260220174252405"]
B, MIN_VALID, AMBIG, UNIF_AMB, UNIF_MAJ, REG_COVER, REG_MIN_CM2, NPERM = 8, 0.5, 0.20, 0.20, 0.90, 0.80, 0.5, 200


def axis_1218(z0: float) -> tuple[float, float, int]:
    zc = int(round(z0 / 8))
    sl = np.asarray(zarr.open_array(PRED + "/3", mode="r")[zc]).astype(np.float32)
    ct3 = np.asarray(zarr.open_array(CT + "/3", mode="r")[zc]) > 0
    ys, xs = np.nonzero((sl * ndi.binary_erosion(ct3, iterations=2)) > 0)
    return float(ys.mean() * 8 + 4), float(xs.mean() * 8 + 4), zc


def axis_0841() -> tuple[float, float]:
    sh = zarr.open_array(VOL0841 + "/0", mode="r").shape
    return sh[1] / 2, sh[2] / 2


def cosmap(seg: Path, cy: float, cx: float):
    x, y, z = (tifffile.imread(seg / f"{c}.tif").astype(np.float64) for c in "xyz")
    P = np.stack([x, y, z], -1)
    ok = (x > 0) & np.isfinite(x)
    n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    r = np.stack([x - cx, y - cy, np.zeros_like(x)], -1)
    r /= np.linalg.norm(r, axis=-1, keepdims=True) + 1e-9
    c = (n * r).sum(-1)
    ok &= np.isfinite(c)
    scale = json.loads((seg / "meta.json").read_text())["scale"][0]
    return np.where(ok, c, np.nan), float(np.nanmedian(z[ok])), scale


def blocks(c: np.ndarray) -> np.ndarray:
    """Signe par bloc : +1, -1, 0 (ambigu), nan (bloc invalide)."""
    H, W = c.shape[0] // B, c.shape[1] // B
    out = np.full((H, W), np.nan)
    for i in range(H):
        for j in range(W):
            v = c[i * B:(i + 1) * B, j * B:(j + 1) * B].ravel()
            v = v[np.isfinite(v)]
            if len(v) < MIN_VALID * B * B:
                continue
            m = np.median(v)
            out[i, j] = 0.0 if abs(m) < AMBIG else np.sign(m)
    return out


def region_cover(s: np.ndarray, blk_cm2: float) -> float:
    nz = np.isfinite(s) & (s != 0)
    if not nz.any():
        return 0.0
    cov = 0
    for sg in (1, -1):
        lab, k = ndi.label(s == sg)  # 4-connexité (structure par défaut)
        if k:
            sizes = ndi.sum(np.ones_like(lab), lab, range(1, k + 1))
            cov += sum(int(n) for n in sizes if n * blk_cm2 >= REG_MIN_CM2)
    return cov / nz.sum()


def classify(s: np.ndarray, blk_cm2: float, rng) -> dict:
    v = s[np.isfinite(s)]
    nv, amb = len(v), float((v == 0).mean()) if len(v) else 1.0
    sv = v[v != 0]
    maj = float(max((sv > 0).mean(), (sv < 0).mean())) if len(sv) else 0.0
    sign = int(np.sign(np.sum(sv))) if len(sv) else 0
    cover = region_cover(s, blk_cm2)
    perm = []
    idx = np.flatnonzero(np.isfinite(s) & (s != 0))
    for _ in range(NPERM):
        p = s.copy()
        p.flat[idx] = rng.permutation(p.flat[idx])
        perm.append(region_cover(p, blk_cm2))
    perm_below = float(np.mean(np.array(perm) < REG_COVER))
    if amb <= UNIF_AMB and maj >= UNIF_MAJ:
        cls = "uniforme"
    elif amb <= UNIF_AMB and cover >= REG_COVER and perm_below >= 0.95:
        cls = "régions"
    elif amb <= UNIF_AMB and cover >= REG_COVER:
        cls = "indéterminé (contrôle négatif)"
    else:
        cls = "incohérent"
    return {"n_blocks": nv, "ambiguous_frac": round(amb, 3), "majority_frac": round(maj, 3), "majority_sign": sign,
            "region_cover": round(cover, 3), "perm_below_frac": round(perm_below, 3), "class": cls}


def summarize(c: np.ndarray) -> dict:
    v = c[np.isfinite(c)]
    return {"median_cos": round(float(np.median(v)), 3), "frac_pos": round(float((v > 0).mean()), 3)}


def main(run: Path, out4: Path, c0841: Path, priv: Path, out: Path) -> None:
    rng = np.random.default_rng(0)
    priv.mkdir(parents=True, exist_ok=True)
    res = {"positive_control": {}, "patches": {}, "axes": {}}
    cy0, cx0 = axis_0841()
    res["axes"]["PHerc0841_volume_center"] = [cy0, cx0]
    for s in SEG0841:
        c, zm, sc = cosmap(c0841 / s / "tifxyz_9.366", cy0, cx0)
        blk = (B / sc * 9.366e-4) ** 2
        sm = blocks(c)
        res["positive_control"][s] = {**summarize(c), **classify(sm, blk, rng)}
    axes = {}
    patches = [("out4", out4)] + [(f"p{i}", run / f"p{i}" / "seg") for i in range(9)]
    for name, seg in patches:
        c_fix, zm, sc = cosmap(seg, *FIXED_1218)
        zk = int(round(zm / 8))
        if zk not in axes:
            axes[zk] = axis_1218(zm)
            res["axes"][f"1218_z3_{zk}"] = [round(axes[zk][0], 1), round(axes[zk][1], 1)]
        cy, cx, _ = axes[zk]
        c, _, _ = cosmap(seg, cy, cx)
        blk = (B / sc * 8.64e-4) ** 2
        sm = blocks(c)
        np.save(priv / f"{name}_signblocks.npy", sm)
        r = {"z_median": round(zm, 1), "fixed_axis": summarize(c_fix), "slice_axis": summarize(c), **classify(sm, blk, rng)}
        res["patches"][name] = r
        if name == "out4":
            res["positive_control"]["out4"] = {**summarize(c), **classify(sm, blk, rng)}
    pc = res["positive_control"]
    pc_ok = all(v["class"] == "uniforme" for v in pc.values()) and all(
        v["majority_sign"] == 1 for v in pc.values())
    P = res["patches"]
    a = {k: abs(P[k]["slice_axis"]["median_cos"]) >= 0.30 for k in ("p2", "p7")}
    b = {k: P[k]["class"] in ("uniforme", "régions") for k in ("p0", "p2", "p4", "p7")}
    nb = sum(b.values())
    if not pc_ok:
        h = "indéterminée (contrôle positif échoué)"
    elif all(a.values()) and nb >= 3:
        h = "soutenue"
    elif (not any(a.values())) or nb <= 1:
        h = "réfutée"
    else:
        h = "indéterminée"
    res.update({"positive_control_pass": pc_ok, "a": a, "b": b, "H-037": h})
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("positive_control_pass", "a", "b", "H-037", "axes")}, ensure_ascii=False))
    for k, v in {**pc, **P}.items():
        print(k, v)


if __name__ == "__main__":
    main(*(Path(a) for a in sys.argv[1:6]))
