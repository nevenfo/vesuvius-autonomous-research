"""EXP-036 — relevé des prédictions officielles PHerc1447 / PHerc0800 (README §2–4). Déterministe, reprenable.

Usage : python -I survey.py <work_dir>
- télécharge les 4 prédictions pleine résolution de chaque segment dans <work>/refs/official/<roll>/<seg>/ ;
- écrit des aperçus privés à 1/4 (<work>/runs/EXP-036/<roll>/<seg>/<model>.png) + médiane des 4 modèles ;
- écrit experiments/EXP-036/survey.json : surface valide (cm²), Spearman par blocs 64 px entre modèles.
"""
from __future__ import annotations

import itertools
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import tifffile
from PIL import Image
from scipy.stats import spearmanr

S3 = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com"
ROLLS = ["PHerc1447", "PHerc0800"]
MODELS = ["ink9um", "reader-v3", "argus-v3", "reader-v4"]
PX_UM = 8.64
HERE = Path(__file__).resolve().parent
Image.MAX_IMAGE_PIXELS = None


def get(url: str) -> bytes:
    for att in range(5):
        try:
            with urllib.request.urlopen(url, timeout=300) as r:
                return r.read()
        except Exception:
            if att == 4:
                raise
            time.sleep(5)


def keys(prefix: str) -> list[str]:
    x = get(f"{S3}/?list-type=2&prefix={prefix}").decode()
    return re.findall(r"<Key>([^<]*)</Key>", x)


def segs(roll: str) -> list[str]:
    x = get(f"{S3}/?list-type=2&prefix={roll}/segments/&delimiter=/").decode()
    return [p.rstrip("/").split("/")[-1] for p in re.findall(r"<Prefix>([^<]*)</Prefix>", x)
            if p.count("/") == 3 and not p.endswith("raw/")]


def model_of(k: str) -> str | None:
    for m in MODELS:
        if f"-{m}" in k or (m == "ink9um" and "ink9um" in k):
            return m
    return None


def blocks(a: np.ndarray, valid: np.ndarray, b: int = 64) -> np.ndarray:
    h, w = (a.shape[0] // b) * b, (a.shape[1] // b) * b
    av = a[:h, :w].reshape(h // b, b, w // b, b).mean((1, 3))
    vv = valid[:h, :w].reshape(h // b, b, w // b, b).mean((1, 3))
    return np.where(vv >= 0.99, av, np.nan).ravel()


def main(work: Path) -> None:
    out = []
    for roll in ROLLS:
        for seg in segs(roll):
            ks = [k for k in keys(f"{roll}/segments/{seg}/ink-detection/") if k.endswith(".tif") and "/downsampled/" not in k]
            d = work / "refs" / "official" / roll / seg
            d.mkdir(parents=True, exist_ok=True)
            arrs = {}
            for k in ks:
                m = model_of(k)
                if m is None:
                    continue
                f = d / f"{m}.tif"
                if not f.exists():
                    f.write_bytes(get(f"{S3}/{k}"))
                a = np.squeeze(tifffile.imread(f))
                if a.ndim == 3:
                    a = a[..., 0]
                arrs[m] = a.astype(np.float32)
            if not arrs:
                continue
            shp = {m: list(a.shape) for m, a in arrs.items()}
            ref = arrs.get("reader-v4", next(iter(arrs.values())))
            same = {m: a for m, a in arrs.items() if a.shape == ref.shape}
            valid = np.ones(ref.shape, bool)
            for a in same.values():
                valid &= a > 0
            pv = work / "runs" / "EXP-036" / roll / seg
            pv.mkdir(parents=True, exist_ok=True)
            for m, a in arrs.items():
                im = Image.fromarray(np.clip(a / max(1.0, float(a.max())) * 255, 0, 255).astype(np.uint8))
                im.resize((max(1, a.shape[1] // 4), max(1, a.shape[0] // 4)), Image.BILINEAR).save(pv / f"{m}.png")
            if len(same) >= 2:
                med = np.median(np.stack([a / max(1.0, float(a.max())) for a in same.values()]), 0)
                Image.fromarray((med * 255).astype(np.uint8)).resize((ref.shape[1] // 4, ref.shape[0] // 4), Image.BILINEAR).save(pv / "median.png")
            rho = {}
            bl = {m: blocks(a, valid) for m, a in same.items()}
            for m1, m2 in itertools.combinations(sorted(bl), 2):
                ok = np.isfinite(bl[m1]) & np.isfinite(bl[m2])
                rho[f"{m1}|{m2}"] = round(float(spearmanr(bl[m1][ok], bl[m2][ok]).statistic), 3) if ok.sum() > 10 else None
            row = {"roll": roll, "segment": seg, "shapes": shp, "valid_cm2": round(float(valid.sum()) * (PX_UM * 1e-4) ** 2, 2),
                   "rho_blocks": rho, "max": {m: float(a.max()) for m, a in arrs.items()}}
            out.append(row)
            print(roll, seg, row["valid_cm2"], rho, flush=True)
    (HERE / "survey.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
