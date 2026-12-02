"""EXP-033 — classifieur d'orientation locale recalibré, test H-038 sur PHerc1447 (README §2-§4). Déterministe (rng 0).

Usage : python orient.py <truth.json> <results.json>
Réutilise cosmap/blocks d'EXP-032/signmap.py (définitions inchangées) ; axe, seuils et région : voir README §4.
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import zarr
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("signmap", HERE.parent / "EXP-032" / "signmap.py")
sm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sm)

S3 = sm.S3
VOL = {
    "0841": sm.VOL0841,
    "1218": sm.CT,
    "1447": f"{S3}/PHerc1447/volumes/20250521151220-8.640um-1.2m-116keV-masked.zarr",
}
VOX_CM = {"0841": 9.366e-4, "1218": 8.64e-4, "1447": 8.64e-4}
W = Path("C:/Users/FlowUP/vesuvius-work")
CACHE0841 = W / "cache/segments/PHerc0841"
CACHE1447 = W / "cache/segments/PHerc1447"
OUT4 = W / "runs/EXP-025/out4"
RUN31 = W / "runs/EXP-031"
MIN_MINORITY, REG_COVER, PERM_Q, NPERM, REG_MIN_CM2 = 0.10, 0.50, 0.95, 200, 0.5
_shape: dict = {}
_axis: dict = {}


def vol_shape(roll: str) -> tuple:
    if roll not in _shape:
        _shape[roll] = zarr.open_array(VOL[roll] + "/0", mode="r").shape
    return _shape[roll]


def axis(roll: str, zm: float) -> tuple[float, float]:
    """Centroïde (y, x) du masque CT>0 érodé (2 it.) sur la tranche niveau 3 la plus proche de zm, x8+4."""
    zc = int(round(zm / 8))
    key = (roll, zc)
    if key not in _axis:
        for att in range(6):  # lecture distante : reprises sur déconnexion serveur
            try:
                ct3 = np.asarray(zarr.open_array(VOL[roll] + "/3", mode="r")[zc]) > 0
                break
            except Exception:
                if att == 5:
                    raise
                time.sleep(5)
        ys, xs = np.nonzero(ndi.binary_erosion(ct3, iterations=2))
        _axis[key] = (float(ys.mean() * 8 + 4), float(xs.mean() * 8 + 4))
    return _axis[key]


def minority_cover(s: np.ndarray, sign: int, blk_cm2: float) -> float:
    nz = np.isfinite(s) & (s == sign)
    if not nz.any():
        return 0.0
    lab, k = ndi.label(nz)  # 4-connexité
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, k + 1))
    return float(sum(int(n) for n in sizes if n * blk_cm2 >= REG_MIN_CM2) / nz.sum())


def stats(s: np.ndarray) -> dict:
    v = s[np.isfinite(s)]
    sv = v[v != 0]
    amb = float((v == 0).mean()) if len(v) else 1.0
    pos, neg = int((sv > 0).sum()), int((sv < 0).sum())
    maj = max(pos, neg) / len(sv) if len(sv) else 0.0
    return {"n_blocks": int(len(v)), "ambiguous_frac": amb, "majority_frac": float(maj),
            "majority_sign": int(np.sign(pos - neg)), "minority_frac": float(1 - maj) if len(sv) else 0.0}


def classify(s: np.ndarray, blk_cm2: float, maj_thr: float, amb_thr: float, seed: int = 0) -> dict:
    st = stats(s)
    out = dict(st)
    if st["ambiguous_frac"] <= amb_thr and st["majority_frac"] >= maj_thr:
        out["class"] = "uniforme"
        return out
    cls = "incohérent"
    if st["ambiguous_frac"] <= amb_thr and st["minority_frac"] >= MIN_MINORITY and st["majority_sign"] != 0:
        minsign = -st["majority_sign"]
        cover = minority_cover(s, minsign, blk_cm2)
        rng = np.random.default_rng(seed)
        idx = np.flatnonzero(np.isfinite(s) & (s != 0))
        perm = []
        for _ in range(NPERM):
            p = s.copy()
            p.flat[idx] = rng.permutation(p.flat[idx])
            perm.append(minority_cover(p, minsign, blk_cm2))
        pb = float(np.mean(np.array(perm) < cover))
        out.update({"minority_cover": cover, "perm_below_frac": pb})
        if cover >= REG_COVER and pb >= PERM_Q:
            cls = "régions"
    out["class"] = cls
    return out


def segmap(seg: Path, roll: str, shift=(0.0, 0.0)):
    """Carte de signe par blocs avec l'axe CT (éventuellement décalé de shift=(dy, dx) voxels)."""
    c0, zm, sc = sm.cosmap(seg, 0.0, 0.0)
    cy, cx = axis(roll, zm)
    c, _, _ = sm.cosmap(seg, cy + shift[0], cx + shift[1])
    return sm.blocks(c), (sm.B / sc * VOX_CM[roll]) ** 2, (cy, cx), zm


def wilson_lo(k: int, n: int, z: float = 1.96) -> float:
    if n == 0:
        return float("nan")
    p = k / n
    d = 1 + z * z / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d


def predict(cl: dict) -> str | None:
    if cl["class"] != "uniforme":
        return None
    return "flip" if cl["majority_sign"] > 0 else "noflip"


def r3(d: dict) -> dict:
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}


def main(truth_json: Path, out: Path) -> None:
    res: dict = {}
    # --- calibration
    cal_objs = {f"0841:{s}": (CACHE0841 / s / "tifxyz_9.366", "0841") for s in sm.SEG0841}
    cal_objs["1218:out4"] = (OUT4, "1218")
    cal_maps = {}
    for name, (seg, roll) in cal_objs.items():
        s, blk, ax, zm = segmap(seg, roll)
        cal_maps[name] = (s, blk)
        res.setdefault("axes", {})[name] = [round(ax[0], 1), round(ax[1], 1)]
    st = {n: stats(s) for n, (s, _) in cal_maps.items()}
    MAJ = max(0.75, min(v["majority_frac"] for v in st.values()) - 0.05)
    AMB = min(0.30, max(v["ambiguous_frac"] for v in st.values()) + 0.05)
    res["thresholds"] = {"MAJ": round(MAJ, 4), "AMB": round(AMB, 4)}
    cal = {n: r3(classify(s, blk, MAJ, AMB)) for n, (s, blk) in cal_maps.items()}
    res["calibration"] = cal
    cal_ok = all(v["class"] == "uniforme" and v["majority_sign"] == 1 for v in cal.values())
    res["calibration_ok"] = cal_ok
    print(res["thresholds"], {n: (v["class"], v["majority_frac"], v["ambiguous_frac"]) for n, v in cal.items()})
    if not cal_ok:
        res["H-038"] = "indéterminée (calibration non uniforme +)"
        out.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
        print(res["H-038"])
        return
    # --- 1447
    truth = {t["id"]: t for t in json.loads(truth_json.read_text(encoding="utf-8"))}
    vsh = vol_shape("1447")
    res["volume_1447_shape"] = list(vsh)
    shifts = [(0.0, 1.5 * vsh[2]), (0.0, -1.5 * vsh[2]), (1.5 * vsh[1], 0.0), (-1.5 * vsh[1], 0.0)]
    rows, shifted = [], [[] for _ in shifts]
    for sid, t in truth.items():
        seg = CACHE1447 / sid
        s, blk, ax, zm = segmap(seg, "1447")
        cl = classify(s, blk, MAJ, AMB)
        pred = predict(cl)
        rows.append({"id": sid, "r_same": t["r_same"], "r_rev": t["r_rev"], "center_corr": t["center_corr"],
                     "truth": t["truth"], "axis": [round(ax[0], 1), round(ax[1], 1)], **r3(cl), "pred": pred})
        for i, sh in enumerate(shifts):
            ss, _, _, _ = segmap(seg, "1447", sh)
            shifted[i].append(predict(classify(ss, blk, MAJ, AMB)))
        print(rows[-1], flush=True)
    det = [i for i, r in enumerate(rows) if r["truth"] in ("flip", "noflip")]
    N = len(det)
    pred_ok = [i for i in det if rows[i]["pred"]]
    n = len(pred_ok)
    k = sum(rows[i]["pred"] == rows[i]["truth"] for i in pred_ok)
    for r in rows:
        r["correct"] = (r["pred"] == r["truth"]) if (r["pred"] and r["truth"] in ("flip", "noflip")) else None
    res["segments_1447"] = rows
    res["N"], res["n"], res["k"] = N, n, k
    res["truth_counts"] = {c: sum(r["truth"] == c for r in rows) for c in ("flip", "noflip", "indéterminée")}
    res["wilson95_lower"] = round(wilson_lo(k, n), 3)
    # --- contrôle négatif
    sh_res, accs, covs = [], [], []
    for i, sh in enumerate(shifts):
        ns = [j for j in det if shifted[i][j]]
        ks = sum(shifted[i][j] == rows[j]["truth"] for j in ns)
        sh_res.append({"shift_yx_vox": [round(sh[0]), round(sh[1])], "n": len(ns), "N": N, "k": ks,
                       "n_over_N": round(len(ns) / N, 3) if N else None,
                       "k_over_n": round(ks / len(ns), 3) if ns else None})
        covs.append(len(ns) / N if N else 0.0)
        if ns:
            accs.append(ks / len(ns))
    mcov = float(np.mean(covs))
    macc = float(np.mean(accs)) if accs else None
    same_truth = len({rows[j]["truth"] for j in det}) <= 1
    unchanged = all(shifted[i][j] == rows[j]["pred"] for i in range(4) for j in det)
    ctrl_info = not (same_truth and unchanged)
    ctrl_pass = bool(ctrl_info and ((macc is not None and macc <= 0.75) or mcov <= 0.40))
    res["negative_control"] = {"shifts": sh_res, "mean_acc": None if macc is None else round(macc, 3),
                               "mean_cov": round(mcov, 3), "informative": ctrl_info, "pass": ctrl_pass}
    # --- décision H-038
    fk, fc = (k / n if n else 0.0), (n / N if N else 0.0)
    if N < 8:
        h = "indéterminée (N < 8)"
    elif fk < 0.80 or fc < 0.40:
        h = "réfutée"
        if not ctrl_pass:
            res["note"] = "critères de réfutation remplis ; contrôle négatif non passé (README §2 ambigu sur la priorité)"
    elif fc >= 0.60 and fk >= 0.90 and ctrl_pass:
        h = "soutenue"
    elif not ctrl_pass:
        h = "indéterminée (contrôle négatif échoué/non informatif)"
    else:
        h = "indéterminée (intermédiaire)"
    if N and len({rows[j]["truth"] for j in det}) == 1:
        h += " — testée dans un seul sens"
    res["H-038"] = h
    print({k_: res[k_] for k_ in ("N", "n", "k", "wilson95_lower", "negative_control", "H-038")})
    # --- application gelée à 1218 (seulement si soutenue)
    if h.startswith("soutenue"):
        app = {}
        objs = [("out4", OUT4)] + [(f"p{i}", RUN31 / f"p{i}" / "seg") for i in range(9)]
        for name, seg in objs:
            s, blk, ax, zm = segmap(seg, "1218")
            cl = classify(s, blk, MAJ, AMB)
            p = predict(cl)
            app[name] = {**r3(cl), "axis": [round(ax[0], 1), round(ax[1], 1)], "flip_prescribed": p,
                         "ink_analysis": "inclus" if p else "exclu"}
        res["application_1218"] = app
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
