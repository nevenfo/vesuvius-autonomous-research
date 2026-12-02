"""EXP-033 — vérité d'orientation par segment PHerc1447 (README §3). Déterministe.

Étapes (reprenables) : liste S3 -> tifxyz + couche 15 du SV -> fenêtre 1024² (pas 256, fraction valide max) ->
rendu VC3D a7d4f88 par défaut -> r_same / r_rev / corr centrale -> classe. Sorties privées sous runs/EXP-033/truth/<id>/,
agrégat truth.json dans runs/EXP-033/.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import tifffile
import zarr

S3 = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com"
WORK = Path("C:/Users/FlowUP/vesuvius-work")
RUNS = WORK / "runs/EXP-033"
CACHE = WORK / "cache/segments/PHerc1447"
VC3D = WORK / "third_party/vc3d/a7d4f88/x/VC3D-a7d4f88-2026-11-27-win64/bin/vc_render_tifxyz.exe"
VOL1447 = f"{S3}/PHerc1447/volumes/20250521151220-8.640um-1.2m-116keV-masked.zarr"
SVNAME = "8.64um-1.2m-116keV-volume-20250521151220.zarr"
WIN, STEP = 1024, 256
D_MIN, R_MIN, CENTER_MIN = 0.20, 0.50, 0.50


def get(url: str) -> bytes | None:
    for _ in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None
        except Exception:
            pass
    raise RuntimeError(url)


def list_prefixes(prefix: str) -> list[str]:
    x = get(f"{S3}/?list-type=2&prefix={prefix}&delimiter=/").decode()
    return [p for p in re.findall(r"<Prefix>([^<]*)</Prefix>", x) if p != prefix]


def list_segments() -> list[dict]:
    out = []
    for p in list_prefixes("PHerc1447/segments/"):
        sid = p.split("/")[-2]
        if sid == "raw":
            continue
        meshes = [m for m in list_prefixes(p + "mesh/") if re.search(r"-on-20250521151220-8\.64um\.tifxyz/$", m)]
        svs = [m for m in list_prefixes(p + "surface-volumes/") if m.endswith(SVNAME + "/")]
        if meshes and svs:
            out.append({"id": sid, "mesh": meshes[0], "sv": svs[0] + "0"})
    return sorted(out, key=lambda d: d["id"])


def fetch_seg(s: dict) -> None:
    d = CACHE / s["id"]
    d.mkdir(parents=True, exist_ok=True)
    for f in ("x.tif", "y.tif", "z.tif", "meta.json"):
        if not (d / f).exists():
            (d / f).write_bytes(get(f"{S3}/{s['mesh']}{f}"))


def sv_layer15(s: dict) -> np.ndarray:
    """Couche 15 du SV (zarr distant, v2 ; compresseur/séparateur lus dans .zarray). Cache .npy."""
    out = CACHE / s["id"] / "sv15.npy"
    if out.exists():
        return np.load(out)
    arr = zarr.open_array(f"{S3}/{s['sv']}", mode="r")
    assert arr.shape[0] == 31 and arr.chunks[0] == 31
    L = np.asarray(arr[15])
    np.save(out, L)
    return L


def best_window(valid: np.ndarray) -> tuple[int, int, float]:
    H, W = valid.shape
    ii = np.pad(np.cumsum(np.cumsum(valid.astype(np.int64), 0), 1), ((1, 0), (1, 0)))
    best = (-1.0, 0, 0)
    for y in range(0, H - WIN + 1, STEP):
        for x in range(0, W - WIN + 1, STEP):
            f = (ii[y + WIN, x + WIN] - ii[y, x + WIN] - ii[y + WIN, x] + ii[y, x]) / (WIN * WIN)
            if f > best[0]:
                best = (f, y, x)
    return best[1], best[2], float(best[0])


def read_window_sv(s: dict, y0: int, x0: int) -> np.ndarray:
    return np.asarray(zarr.open_array(f"{S3}/{s['sv']}", mode="r")[:, y0:y0 + WIN, x0:x0 + WIN])


def render(seg: Path, out: Path, y0: int, x0: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    if len(list(out.glob("*.tif"))) == 31:
        return
    cmd = [str(VC3D), "-v", VOL1447, "-s", str(seg), "--tif-output", str(out), "--scale", "1", "-g", "0", "-n", "31",
           "--crop-x", str(x0), "--crop-y", str(y0), "--crop-width", str(WIN), "--crop-height", str(WIN),
           "--log-path", str(out.parent / "render.log"), "--timeout", "60"]
    subprocess.run(cmd, check=True)


def corr(a: np.ndarray, b: np.ndarray, m: np.ndarray) -> float:
    a, b = a[m].astype(np.float64), b[m].astype(np.float64)
    if len(a) < 1000 or a.std() == 0 or b.std() == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def truth_one(s: dict) -> dict:
    sid = s["id"]
    d = RUNS / "truth" / sid
    d.mkdir(parents=True, exist_ok=True)
    fetch_seg(s)
    L = sv_layer15(s)
    y0, x0, fv = best_window(L > 0)
    render(CACHE / sid, d / "render", y0, x0)
    pub = read_window_sv(s, y0, x0)
    ren = np.stack([tifffile.imread(d / "render" / f"{k:02d}.tif") for k in range(31)])
    assert ren.shape == pub.shape, (ren.shape, pub.shape)
    m = [(pub[j] > 0) for j in range(31)]
    rs, rr = [], []
    for j in range(31):
        for lst, k in ((rs, j), (rr, 30 - j)):
            lst.append(corr(pub[j], ren[k], m[j] & (ren[k] > 0)))
    r_same, r_rev = float(np.nanmean(rs)), float(np.nanmean(rr))
    cc = rs[15]
    if not np.isfinite(cc) or cc < CENTER_MIN:
        truth = "indéterminée"
    elif r_same - r_rev >= D_MIN and r_same >= R_MIN:
        truth = "noflip"
    elif r_rev - r_same >= D_MIN and r_rev >= R_MIN:
        truth = "flip"
    else:
        truth = "indéterminée"
    return {"id": sid, "sv_shape": list(L.shape), "window_yx": [y0, x0], "valid_frac": round(fv, 3),
            "r_same": round(r_same, 3), "r_rev": round(r_rev, 3), "center_corr": round(cc, 3), "truth": truth}


def main() -> None:
    RUNS.mkdir(parents=True, exist_ok=True)
    segs = list_segments()
    print(len(segs), "segments", flush=True)
    res = []
    for s in segs:
        r = truth_one(s)
        print(r, flush=True)
        res.append(r)
        (RUNS / "truth.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
