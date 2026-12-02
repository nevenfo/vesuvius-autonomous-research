"""EXP-037 — score des juges et verdict H-040 (README §2). Déterministe.

Usage : python -I score.py <work_dir>
Lit experiments/EXP-037/judges/{A,B}_<juge>.md (tableaux `fichier | lettre | confiance | alternative`),
la clé privée <work>/runs/EXP-037/deck_key.json, c1.json et sealed_ids.json ; écrit results.json.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
EQUIV = {"Ϲ": "Σ", "C": "Σ", "Є": "Ε", "E": "Ε", "ω": "Ω", "A": "Α", "O": "Ο", "I": "Ι", "T": "Τ", "Y": "Υ",
         "K": "Κ", "M": "Μ", "N": "Ν", "P": "Ρ", "X": "Χ", "H": "Η", "Z": "Ζ", "B": "Β"}
NAMES = {"alpha": "Α", "beta": "Β", "gamma": "Γ", "delta": "Δ", "epsilon": "Ε", "zeta": "Ζ", "eta": "Η", "theta": "Θ",
         "iota": "Ι", "kappa": "Κ", "lambda": "Λ", "mu": "Μ", "nu": "Ν", "xi": "Ξ", "omicron": "Ο", "pi": "Π",
         "rho": "Ρ", "sigma": "Σ", "tau": "Τ", "upsilon": "Υ", "phi": "Φ", "chi": "Χ", "psi": "Ψ", "omega": "Ω"}


def norm(s: str) -> str:
    s = s.strip().strip("`*").strip()
    low = unicodedata.normalize("NFKD", s.lower())
    if not s or "aucun" in low or low in {"none", "-", "—"}:
        return "aucune"
    if 0x370 <= ord(s[0]) <= 0x3FF:
        c = EQUIV.get(s[0], s[0])
        return EQUIV.get(c.upper(), c.upper()) if c != "ω" else "Ω"
    for k, v in NAMES.items():
        if re.search(rf"\b{k}\b", low):
            return v
    c = s[0]
    c = EQUIV.get(c, c)
    return EQUIV.get(c.upper(), c.upper()) if c.isalpha() else "aucune"


def parse(md: str) -> dict[str, tuple[str, int]]:
    out = {}
    for line in md.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.search(r"\.png", cells[0]):
            continue
        name = re.search(r"[ab]\d\d_\d{4}\.png", cells[0])
        if not name:
            continue
        conf = re.search(r"\d", cells[2])
        out[name.group(0)] = (norm(cells[1]), int(conf.group(0)) if conf else 1)
    return out


def main(work: Path) -> None:
    key = json.loads((work / "runs/EXP-037/deck_key.json").read_text(encoding="utf-8"))
    sealed = {g["id"]: g for g in json.loads((HERE / "sealed_ids.json").read_text(encoding="utf-8"))["glyphs"]}
    c1 = {r["id"]: r for r in json.loads((HERE / "c1.json").read_text(encoding="utf-8"))}
    res = {"judges": {}, "glyphs": {}}
    votes = {d: {gid: [] for gid in sealed} for d in "AB"}
    valid_judges = {"A": 0, "B": 0}
    for f in sorted((HERE / "judges").glob("*.md")):
        d, judge = f.stem.split("_", 1)
        ans = parse(f.read_text(encoding="utf-8"))
        bg = [ans.get(n.split("/")[1]) for n, m in key.items() if n.startswith(d + "/") and m["kind"] == "background"]
        false_letters = sum(1 for a in bg if a and a[0] != "aucune" and a[1] >= 2)
        ok = false_letters <= 2 and len(ans) >= 16
        res["judges"][f.stem] = {"n_answers": len(ans), "bg_false_letters_conf2": false_letters, "valid": ok}
        if not ok:
            continue
        valid_judges[d] += 1
        for n, m in key.items():
            if n.startswith(d + "/") and m["kind"] == "glyph":
                a = ans.get(n.split("/")[1])
                votes[d][m["id"]].append(a[0] if a else "aucune")
    n_id = 0
    for gid, g in sealed.items():
        target = EQUIV.get(g["letter"], g["letter"])
        row = {"sealed": g["letter"], "C1": c1[gid]["C1"], "r": c1[gid]["r"], "null_q99": c1[gid]["null_q99"]}
        for d, c in (("A", "C2"), ("B", "C3")):
            v = votes[d][gid]
            row[f"votes_{d}"] = v
            row[c] = None if valid_judges[d] < 2 else sum(x == target for x in v) >= 2
        row["identified"] = bool(row["C1"] and row["C2"] and row["C3"])
        n_id += row["identified"]
        res["glyphs"][gid] = row
    any_c2 = any(r["C2"] for r in res["glyphs"].values())
    any_c1 = any(r["C1"] for r in res["glyphs"].values())
    if n_id >= 1:
        verdict = "soutenue"
    elif valid_judges["A"] >= 2 and (not any_c2 or not any_c1):
        verdict = "réfutée"
    else:
        verdict = "indéterminée"
    res.update({"valid_judges": valid_judges, "n_identified": n_id, "H-040": verdict})
    (HERE / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
