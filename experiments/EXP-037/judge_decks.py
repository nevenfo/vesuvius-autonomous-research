"""EXP-037 — paquets aveugles pour les juges (README §2, §4). Déterministe (graine 0 pour les fonds et les noms).

Usage : python -I judge_decks.py <work_dir> <deck_dir>
Paquet A : 8 glyphes reader-v4 + 8 fonds reader-v4 (segments sans zone candidate, 2 boîtes chacun).
Paquet B : 8 glyphes reader-v2-LO (même boîte) + 8 fonds reader-v2-LO (sorties flip EXP-034).
Écrit <deck_dir>/{A,B}/<nom opaque>.png et la clé privée <work>/runs/EXP-037/deck_key.json (hors dépôt).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import tifffile
from PIL import Image

HERE = Path(__file__).resolve().parent
B = 640
BG_A = ["20250703034159-auto_grown_20250703034159599", "20250703025628-auto_grown_20250703025628283",
        "20250502183421-auto_grown_20250502161744358", "20251105093211-z_dbg_gen_00320"]
BG_B = ["20250502185519-auto_grown_20250502164303733", "20250502184845-auto_grown_20250502164121265",
        "20250502184201-auto_grown_20250502163549332", "20250502180748-auto_grown_20250502160748721",
        "20250502182142-auto_grown_20250502161324419"]


def load(p: Path) -> np.ndarray:
    a = np.squeeze(tifffile.imread(p)).astype(np.float32)
    return a[..., 0] if a.ndim == 3 else a


def to_png(c: np.ndarray, out: Path) -> None:
    lo, hi = np.percentile(c, 1), np.percentile(c, 99.7)
    Image.fromarray((np.clip((c - lo) / (hi - lo + 1e-6), 0, 1) * 255).astype(np.uint8)).save(out)


def rand_box(a: np.ndarray, rng) -> tuple[int, int]:
    for _ in range(100000):
        y = int(rng.integers(B // 2, a.shape[0] - B // 2))
        x = int(rng.integers(B // 2, a.shape[1] - B // 2))
        if (a[y - B // 2: y + B // 2, x - B // 2: x + B // 2] > 0).mean() >= 0.95:
            return y, x
    raise RuntimeError("aucune boîte valide")


def main(work: Path, deck: Path) -> None:
    rng = np.random.default_rng(0)
    sealed = json.loads((HERE / "sealed_ids.json").read_text(encoding="utf-8"))["glyphs"]
    items = {"A": [], "B": []}
    for g in sealed:
        for d, p in (("A", work / "refs/official/PHerc1447" / g["segment"] / "reader-v4.tif"),
                     ("B", work / "runs/EXP-037" / g["segment"] / "pred_lo.tif")):
            a = load(p)
            items[d].append(({"kind": "glyph", "id": g["id"]}, a[g["cy"] - B // 2: g["cy"] + B // 2, g["cx"] - B // 2: g["cx"] + B // 2]))
    for k in range(8):
        seg = BG_A[k // 2]
        a = load(work / "refs/official/PHerc1447" / seg / "reader-v4.tif")
        y, x = rand_box(a, rng)
        items["A"].append(({"kind": "background", "segment": seg, "cy": y, "cx": x}, a[y - B // 2: y + B // 2, x - B // 2: x + B // 2]))
    for k in range(8):
        seg = BG_B[k % 5]
        a = load(work / "runs/EXP-034" / seg / "flip" / "pred_own.tif")
        y, x = rand_box(a, rng)
        items["B"].append(({"kind": "background", "segment": seg, "cy": y, "cx": x}, a[y - B // 2: y + B // 2, x - B // 2: x + B // 2]))
    key = {}
    for d, lst in items.items():
        (deck / d).mkdir(parents=True, exist_ok=True)
        names = rng.permutation(len(lst))
        for (meta, crop), n in zip(lst, names):
            name = f"{d.lower()}{int(n):02d}_{int(rng.integers(1000, 9999))}.png"
            to_png(crop, deck / d / name)
            key[f"{d}/{name}"] = meta
    (work / "runs/EXP-037").mkdir(parents=True, exist_ok=True)
    (work / "runs/EXP-037/deck_key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(key), "images")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
