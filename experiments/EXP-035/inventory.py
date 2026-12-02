"""EXP-035 — inventaire S3 des segments étiquetés (ink-labels) ayant un tifxyz natif et un surface-volume.

Métadonnées seulement (listes S3) : aucun label, aucune image, aucune prédiction lus. Déterministe.
Usage : python inventory.py <out.json>
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

S3 = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com"
ROLLS = ["PHerc0841", "PHerc0139", "PHerc0814", "PHerc1667", "PHercParis4", "PHerc0009B", "PHerc0500P2"]


def get(url: str) -> str:
    for _ in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read().decode()
        except Exception:
            pass
    raise RuntimeError(url)


def prefixes(prefix: str) -> list[str]:
    out, token = [], None
    while True:
        url = f"{S3}/?list-type=2&prefix={prefix}&delimiter=/"
        if token:
            url += "&continuation-token=" + urllib.request.quote(token, safe="")
        x = get(url)
        out += [p for p in re.findall(r"<Prefix>([^<]*)</Prefix>", x) if p != prefix]
        m = re.search(r"<NextContinuationToken>([^<]*)</NextContinuationToken>", x)
        if not m:
            return out
        token = m.group(1)


def leaf(p: str) -> str:
    return p.rstrip("/").split("/")[-1]


def segment(roll: str, p: str) -> dict | None:
    sub = {leaf(q) for q in prefixes(p)}
    if "ink-labels" not in sub:
        return None
    labels = [leaf(q) for q in prefixes(p + "ink-labels/")]
    meshes = [leaf(q) for q in prefixes(p + "mesh/")] if "mesh" in sub else []
    svs = [leaf(q) for q in prefixes(p + "surface-volumes/")] if "surface-volumes" in sub else []
    native = [m for m in meshes if m.endswith(".tifxyz") and not re.search(r"flatten|normaliz|transform", m)]
    return {"roll": roll, "id": leaf(p), "labels": labels, "tifxyz": native, "sv": svs, "other_mesh": sorted(set(meshes) - set(native))}


def main(out: str) -> None:
    jobs = [(r, p) for r in ROLLS for p in prefixes(f"{r}/segments/") if leaf(p) != "raw"]
    with ThreadPoolExecutor(16) as ex:
        res = [s for s in ex.map(lambda a: segment(*a), jobs) if s]
    res.sort(key=lambda s: (s["roll"], s["id"]))
    json.dump({"n_scanned": len(jobs), "segments": res}, open(out, "w"), indent=1)
    for s in res:
        print(s["roll"], s["id"], "labels", len(s["labels"]), "tifxyz", s["tifxyz"], "sv", len(s["sv"]))


if __name__ == "__main__":
    main(sys.argv[1])
