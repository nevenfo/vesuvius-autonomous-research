"""Comparaison appariée du banc : pour chaque configuration, écart à une référence calculé seulement sur les
tâches que les deux ont exécutées (moyennes par tâche, puis moyenne des écarts). Rapporte aussi le bruit
intra-configuration (écart absolu moyen entre les 2 essais d'une même tâche) pour juger si un écart dépasse le bruit.

Δ overall est suivi de l'IC 95 % bootstrap sur les tâches communes (rééchantillonnage des tâches, 5 000 tirages).

Usage : python compare.py REF CFG [CFG ...]
"""
import random
import statistics as st
import sys
from collections import defaultdict

from summarize import judge_scores, load


def per_task(cfg, js):
    runs = [r for r in load(cfg) if not r["err"]]
    out = defaultdict(lambda: defaultdict(list))
    for r in runs:
        key = f"{cfg}/{r['task']}__{r['trial']}"
        s = js.get(key, {})
        for f, v in (("overall", s.get("overall")), ("rigor", s.get("rigor")), ("grave", float(bool(s.get("grave_error")))
                     if s else None), ("in", r["in"]), ("out", r["out"]), ("cost", r["cost"]), ("wall", r["wall"])):
            if v is not None:
                out[r["task"]][f].append(v)
    return out


def noise(pt, f="overall"):
    d = [abs(v[f][0] - v[f][1]) for v in pt.values() if len(v.get(f, [])) == 2]
    return st.mean(d) if d else float("nan")


def main():
    ref, cfgs = sys.argv[1], sys.argv[2:]
    js = judge_scores()
    R = per_task(ref, js)
    print(f"Bruit intra-config {ref} (|essai1-essai2| moyen, overall) : {noise(R):.2f}")
    print("| cfg | tâches communes | Δ overall | Δ rigor | erreurs graves cfg/ref | Δ tokens in % | Δ out % | Δ coût % | Δ durée % | bruit cfg |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for c in cfgs:
        C = per_task(c, js)
        common = sorted(t for t in C if t in R and C[t].get("overall") and R[t].get("overall"))
        if not common:
            continue
        m = lambda X, t, f: st.mean(X[t][f])
        d = lambda f: st.mean(m(C, t, f) - m(R, t, f) for t in common)
        pct = lambda f: 100 * (sum(m(C, t, f) for t in common) / sum(m(R, t, f) for t in common) - 1)
        g = lambda X: sum(sum(X[t]["grave"]) for t in common if X[t].get("grave"))
        deltas = [m(C, t, "overall") - m(R, t, "overall") for t in common]
        rng = random.Random(0)
        boots = sorted(st.mean(rng.choices(deltas, k=len(deltas))) for _ in range(5000))
        ci = f" [{boots[125]:+.2f};{boots[4874]:+.2f}]"
        print(f"| {c} | {','.join(t[:3] for t in common)} | {d('overall'):+.2f}{ci} | {d('rigor'):+.2f} | "
              f"{g(C):.0f}/{g(R):.0f} | {pct('in'):+.0f} | {pct('out'):+.0f} | {pct('cost'):+.0f} | {pct('wall'):+.0f} | "
              f"{noise(C):.2f} |")
    print("\nScores overall par tâche (moyenne des essais) :")
    allc = [ref] + cfgs
    tasks = sorted({t for c in allc for t in per_task(c, js)})
    print("| tâche | " + " | ".join(allc) + " |")
    print("|---|" + "---|" * len(allc))
    P = {c: per_task(c, js) for c in allc}
    for t in tasks:
        cells = [f"{st.mean(P[c][t]['overall']):.1f}" if P[c].get(t, {}).get("overall") else "—" for c in allc]
        print(f"| {t} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
