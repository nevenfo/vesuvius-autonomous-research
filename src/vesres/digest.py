"""Digest déterministe d'un log volumineux (entraînement, inférence, VC3D, téléchargements).

But : lire l'essentiel d'un log sans l'injecter brut dans le contexte — métriques (première/dernière valeur, min,
max, tendance), signatures d'erreurs dédupliquées, progression, début et fin — avec références (n° d'enregistrement)
vers le fichier brut, qui reste la source de vérité. Les barres de progression (`\\r`) sont des enregistrements.

    python -m vesres.digest LOG [LOG ...] [--json] [--grep REGEX [-C N]] [--max-keys 20]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import OrderedDict
from pathlib import Path

ERR_RE = re.compile(
    r"Traceback|Error\b|Exception\b|CUDA out of memory|OutOfMemory|\bOOM\b|Killed|Segmentation fault|"
    r"\bFAIL|\bfatal\b|\bnan\b|\binf\b|rc=[1-9]|exit(?: code|ed with)? [1-9]|WARNING|Warning:",
    re.IGNORECASE,
)
METRIC_RE = re.compile(r"(?<![\w.])([A-Za-z_][\w./-]{0,40}?)\s*[=:]\s*(-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?|nan|inf)(?![\w.-])")
PROGRESS_RE = re.compile(r"(\d+)/(\d+)\s*\[")
RATE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(it/s|s/it)")
NUM_RE = re.compile(r"\d+(?:\.\d+)?")
SKIP_KEYS = {"http", "https", "c", "C", "s3"}


def records(text: str) -> list[str]:
    return [r.strip() for r in re.split(r"[\r\n]+", text) if r.strip()]


def _signature(rec: str) -> str:
    return NUM_RE.sub("N", rec)[:160]


def _trend(vals: list[float]) -> str:
    finite = [v for v in vals if math.isfinite(v)]
    if len(finite) < 4:
        return "n/a"
    k = max(1, len(finite) // 10)
    a, b = sum(finite[:k]) / k, sum(finite[-k:]) / k
    scale = max(abs(a), abs(b), 1e-12)
    rel = (b - a) / scale
    return "stable" if abs(rel) < 0.02 else ("hausse" if rel > 0 else "baisse") + f" {rel:+.0%}"


def _profile(vals: list[float], bins: int = 10) -> list[float] | None:
    """Moyenne par décile : rend visibles les ruptures en cours de run (effondrement de débit, divergence)."""
    finite = [v for v in vals if math.isfinite(v)]
    if len(finite) < 2 * bins:
        return None
    n = len(finite)
    return [sum(c) / len(c) for c in (finite[i * n // bins:(i + 1) * n // bins] for i in range(bins))]


def digest(path: Path, max_keys: int = 20) -> dict:
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    recs = records(text)
    series: "OrderedDict[str, list[tuple[int, float]]]" = OrderedDict()
    errors: "OrderedDict[str, dict]" = OrderedDict()
    progress = None
    for i, r in enumerate(recs):
        for k, v in METRIC_RE.findall(r):
            if k in SKIP_KEYS:
                continue
            series.setdefault(k, []).append((i, float(v)))
        for v, unit in RATE_RE.findall(r):  # débit tqdm normalisé en it/s
            series.setdefault("it/s", []).append((i, float(v) if unit == "it/s" else 1 / max(float(v), 1e-9)))
        m = PROGRESS_RE.findall(r)
        if m:
            progress = (int(m[-1][0]), int(m[-1][1]), i)
        if ERR_RE.search(r):
            e = errors.setdefault(_signature(r), {"count": 0, "first": i, "last": i, "sample": r[:240]})
            e["count"] += 1
            e["last"] = i
    metrics = {}
    for k, pts in sorted(series.items(), key=lambda kv: -len(kv[1]))[:max_keys]:
        vals = [v for _, v in pts]
        finite = [(i, v) for i, v in pts if math.isfinite(v)]
        lo = min(finite, key=lambda p: p[1]) if finite else (None, math.nan)
        hi = max(finite, key=lambda p: p[1]) if finite else (None, math.nan)
        metrics[k] = {"n": len(vals), "first": vals[0], "last": vals[-1], "min": lo[1], "min_at": lo[0],
                      "max": hi[1], "max_at": hi[0], "nonfinite": len(vals) - len(finite), "trend": _trend(vals),
                      "profile": _profile(vals)}
    tail, seen = [], set()
    for r in reversed(recs):  # fin dédupliquée (les barres tqdm se répètent)
        s = _signature(r)
        if s not in seen:
            seen.add(s)
            tail.append(r[:240])
        if len(tail) == 8:
            break
    return {
        "path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()[:16],
        "records": len(recs), "head": [r[:240] for r in recs[:5]], "tail": tail[::-1],
        "progress": None if progress is None else {"done": progress[0], "total": progress[1], "at": progress[2]},
        "metrics": metrics, "errors": list(errors.values()), "error_signatures": len(errors),
    }


def grep(path: Path, pattern: str, context: int = 0) -> list[str]:
    recs = records(path.read_bytes().decode("utf-8", errors="replace"))
    rx, out = re.compile(pattern), []
    for i, r in enumerate(recs):
        if rx.search(r):
            for j in range(max(0, i - context), min(len(recs), i + context + 1)):
                out.append(f"{j}: {recs[j][:400]}")
    return out


def render(d: dict) -> str:
    L = [f"## {d['path']}", f"{d['bytes']} o, {d['records']} enregistrements, sha256 {d['sha256']}"]
    if d["progress"]:
        p = d["progress"]
        L.append(f"progression : {p['done']}/{p['total']} (enr. {p['at']})")
    if d["metrics"]:
        L.append("métriques (n, première → dernière, min@enr, max@enr, tendance 1er→dernier décile ; profil = moy./décile) :")
        for k, m in d["metrics"].items():
            nf = f", non finies {m['nonfinite']}" if m["nonfinite"] else ""
            L.append(f"- {k}: n={m['n']}, {m['first']:g} → {m['last']:g}, min {m['min']:g}@{m['min_at']}, "
                     f"max {m['max']:g}@{m['max_at']}, {m['trend']}{nf}")
            if m.get("profile"):
                L.append("  profil : " + " ".join(f"{v:.3g}" for v in m["profile"]))
    L.append(f"erreurs/alertes : {d['error_signatures']} signature(s)")
    for e in d["errors"][:15]:
        L.append(f"- ×{e['count']} enr. {e['first']}–{e['last']} : {e['sample']}")
    if d["error_signatures"] > 15:
        L.append(f"- … {d['error_signatures'] - 15} autres signatures (--json)")
    L.append("début :")
    L += [f"  {r}" for r in d["head"]]
    L.append("fin :")
    L += [f"  {r}" for r in d["tail"]]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("logs", nargs="+", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--grep")
    ap.add_argument("-C", type=int, default=0)
    ap.add_argument("--max-keys", type=int, default=20)
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    for p in a.logs:
        if a.grep:
            print("\n".join(grep(p, a.grep, a.C)))
        elif a.json:
            print(json.dumps(digest(p, a.max_keys), ensure_ascii=False, indent=1))
        else:
            print(render(digest(p, a.max_keys)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
