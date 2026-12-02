"""EXP-034 — statistique d'encre sans label, décision par segment, contrôle positif, verdict H-039 (README §2, §4).
Déterministe. Usage : python experiments/EXP-034/inkside.py   (sorties privées lues sous vesuvius-work/runs/EXP-034).
Écrit experiments/EXP-034/results.json (agrégats) et runs/EXP-034/blind/{blind_XX.png,blind_key.json} (privés).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import tifffile
import zarr
from scipy import ndimage

W = Path("C:/Users/FlowUP/vesuvius-work")
RUNS = W / "runs/EXP-034"
HERE = Path(__file__).parent
RHO = 1.5
R_SEGS = ["20250502185519-auto_grown_20250502164303733", "20250502184845-auto_grown_20250502164121265",
          "20250502184201-auto_grown_20250502163549332"]
T_SEGS = ["20250502180748-auto_grown_20250502160748721", "20250502182142-auto_grown_20250502161324419"]


def layer15(sv: Path) -> np.ndarray:
    return np.asarray(zarr.open_array(str(sv / "0"), mode="r")[15])


def stat(pred: np.ndarray, valid: np.ndarray) -> float:
    v = np.sort(pred[valid].astype(np.float64))
    k = max(1, math.ceil(0.01 * len(v)))
    return float(v[-k:].mean() - np.median(v))


def decide(pred_a: Path, sv_a: Path, pred_b: Path, sv_b: Path, pix_um: float, s_def: float | None):
    """a = noflip/défaut, b = flip. Retourne dict. s_def=None : calibration (plancher = S_noflip lui-même)."""
    pa, pb = tifffile.imread(pred_a), tifffile.imread(pred_b)
    la, lb = layer15(sv_a), layer15(sv_b)
    assert pa.shape == pb.shape == la.shape == lb.shape, (pa.shape, pb.shape, la.shape, lb.shape)
    common = (la > 0) & (lb > 0)
    er = ndimage.distance_transform_edt(np.pad(common, 1))[1:-1, 1:-1] > 1000.0 / pix_um
    s_no, s_fl = stat(pa, er), stat(pb, er)
    rho = s_fl / s_no if s_no > 0 else float("inf")
    floor = s_no if s_def is None else s_def
    if max(s_fl, s_no) < floor:
        dec = "indéterminé"
    elif rho >= RHO:
        dec = "flip"
    elif rho <= 1 / RHO:
        dec = "noflip"
    else:
        dec = "indéterminé"
    return {"S_noflip": round(s_no, 3), "S_flip": round(s_fl, 3), "rho": round(rho, 3), "decision": dec,
            "n_valid": int(er.sum()), "valid_common_frac": round(float(common.mean()), 3)}, pa, pb


def main() -> None:
    cal, _, _ = decide(W / "runs/EXP-030/pred_own.tif", W / "runs/EXP-030/seg/sv.zarr",
                       W / "runs/EXP-030/flip/pred_own.tif", W / "runs/EXP-030/flip/seg/sv.zarr", 9.366, None)
    s_def = cal["S_noflip"]
    res = {"w00": cal, "S_default_0841": s_def, "segments": {}}
    maps = []
    for grp, ids in (("R", R_SEGS), ("T", T_SEGS)):
        for sid in ids:
            d = RUNS / sid
            r, pa, pb = decide(d / "noflip/pred_own.tif", d / "noflip/seg/sv.zarr", d / "flip/pred_own.tif",
                               d / "flip/seg/sv.zarr", 8.64, s_def)
            r["group"] = grp
            res["segments"][sid] = r
            maps += [(sid, "noflip", pa), (sid, "flip", pb)]
    T = [res["segments"][s]["decision"] for s in T_SEGS]
    R = [res["segments"][s]["decision"] for s in R_SEGS]
    ctrl = cal["decision"] == "flip" and T.count("flip") >= 1 and T.count("noflip") == 0
    if not ctrl:
        verdict = "indéterminée (contrôle positif échoué : arrêt, audit §9)"
    elif R.count("noflip") >= 2 and R.count("flip") == 0:
        verdict = "soutenue (b)"
    elif R.count("flip") >= 2 and R.count("noflip") == 0:
        verdict = "réfutée (a)"
    else:
        verdict = "indéterminée"
    res.update({"positive_control_passed": ctrl, "R_decisions": R, "T_decisions": T, "H-039": verdict})
    (HERE / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    # cartes à l'aveugle (privées), noms permutés, graine 0
    from PIL import Image
    b = RUNS / "blind"
    b.mkdir(exist_ok=True)
    perm = np.random.default_rng(0).permutation(len(maps))
    key = {}
    for n, i in enumerate(perm):
        sid, side, p = maps[i]
        name = f"blind_{n:02d}.png"
        Image.fromarray(p.astype(np.uint8)).save(b / name)
        key[name] = {"segment": sid, "side": side}
    (b / "blind_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
