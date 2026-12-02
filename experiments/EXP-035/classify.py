"""EXP-035 phase 0 — classement d'orientation des segments étiquetés (géométrie seule : aucun label, aucune image,
aucune prédiction lus). Classifieur EXP-033 figé (MAJ 0,9445, AMB 0,0672, blocs 8×8, axe = centroïde CT niveau 3),
avec une seule correction déclarée : gradients calculés seulement sur sommets valides dont les 8 voisins sont valides
(réserve 5 de la revue EXP-033). Déterministe.

Usage : python classify.py <inventory.json> <out.json>
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import tifffile
import zarr
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("signmap", HERE.parent / "EXP-032" / "signmap.py")
sm = importlib.util.module_from_spec(_s)
_s.loader.exec_module(sm)
S3 = sm.S3
MAJ, AMB = 0.9445, 0.0672
CACHE = Path("C:/Users/FlowUP/vesuvius-work/cache/segments")
PREF = ("9.36", "8.64")  # résolutions 8–9 µm (7,91 µm : aucun volume public) d'abord, sinon ≈ 2,4 µm


def get(url: str) -> bytes:
    for att in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception:
            if att == 4:
                raise
            time.sleep(3)


def pick(tifxyz: list[str]) -> str:
    base = [m for m in tifxyz if not m.endswith("-t2.tifxyz")]
    for p in PREF:
        c = [m for m in base if p in m]
        if c:
            return sorted(c)[0]
    c = [m for m in base if re.search(r"-2\.(399|4|403|401)um", m)]
    return sorted(c)[0]


def volume_url(roll: str, mesh: str) -> str:
    vid = re.search(r"-on-(\d{14})-", mesh).group(1)
    x = get(f"{S3}/?list-type=2&prefix={roll}/volumes/{vid}&delimiter=/").decode()
    v = [p for p in re.findall(r"<Prefix>([^<]*)</Prefix>", x) if p.rstrip("/").endswith("-masked.zarr")]
    return f"{S3}/{v[0].rstrip('/')}"


def fetch_mesh(roll: str, sid: str, mesh: str) -> Path:
    d = CACHE / roll / sid / mesh
    if not (d / "z.tif").exists():
        d.mkdir(parents=True, exist_ok=True)
        for f in ("meta.json", "x.tif", "y.tif", "z.tif"):
            (d / f).write_bytes(get(f"{S3}/{roll}/segments/{sid}/mesh/{mesh}/{f}"))
    return d


def cosmap_valid(seg: Path, cy: float, cx: float):
    x, y, z = (tifffile.imread(seg / f"{c}.tif").astype(np.float64) for c in "xyz")
    ok = (x > 0) & np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
    ok_n = ndi.binary_erosion(ok, structure=np.ones((3, 3)), border_value=0)
    P = np.stack([x, y, z], -1)
    n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    r = np.stack([x - cx, y - cy, np.zeros_like(x)], -1)
    r /= np.linalg.norm(r, axis=-1, keepdims=True) + 1e-9
    c = (n * r).sum(-1)
    ok_n &= np.isfinite(c)
    return np.where(ok_n, c, np.nan)


def retry(f, *a):
    for att in range(8):
        try:
            return f(*a)
        except Exception:
            if att == 7:
                raise
            time.sleep(5)


def axis(vol: str, zm: float, level0_z: int) -> tuple[float, float]:
    a3 = zarr.open_array(vol + "/3", mode="r")
    f = level0_z / a3.shape[0]
    zc = min(a3.shape[0] - 1, int(round(zm / f)))
    ct = np.asarray(a3[zc]) > 0
    ys, xs = np.nonzero(ndi.binary_erosion(ct, iterations=2))
    return float(ys.mean() * f + f / 2), float(xs.mean() * f + f / 2)


def main(inv: Path, out: Path) -> None:
    segs = json.loads(inv.read_text())["segments"]
    res = []
    for s in segs:
        mesh = pick(s["tifxyz"])
        d = fetch_mesh(s["roll"], s["id"], mesh)
        vol = retry(volume_url, s["roll"], mesh)
        z = tifffile.imread(d / "z.tif").astype(np.float64)
        zm = float(np.median(z[z > 0]))
        sh0 = retry(lambda: zarr.open_array(vol + "/0", mode="r").shape)
        cy, cx = retry(axis, vol, zm, sh0[0])
        c = cosmap_valid(d, cy, cx)
        st = sm.blocks(c)
        v = st[np.isfinite(st)]
        sv = v[v != 0]
        pos, neg = int((sv > 0).sum()), int((sv < 0).sum())
        maj = max(pos, neg) / len(sv) if len(sv) else 0.0
        amb = float((v == 0).mean()) if len(v) else 1.0
        cls = "uniforme" if (amb <= AMB and maj >= MAJ) else "non-uniforme"
        sign = int(np.sign(pos - neg))
        row = {"roll": s["roll"], "id": s["id"], "mesh": mesh, "volume": vol.split("/")[-1], "axis_yx": [round(cy, 1), round(cx, 1)],
               "z_median": round(zm, 1), "n_blocks": int(len(v)), "ambiguous_frac": round(amb, 4), "majority_frac": round(maj, 4),
               "majority_sign": sign, "median_cos": round(float(np.nanmedian(c)), 3), "class": cls,
               "orientation": ("sortant" if sign > 0 else "rentrant") if cls == "uniforme" else "indéterminé"}
        res.append(row)
        print(row["roll"], row["id"][:40], row["class"], row["orientation"], row["majority_frac"], row["ambiguous_frac"], row["median_cos"], flush=True)
    out.write_text(json.dumps({"MAJ": MAJ, "AMB": AMB, "segments": res}, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
