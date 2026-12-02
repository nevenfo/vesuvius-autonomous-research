"""Juge aveugle du banc : pour chaque tâche, toutes les réponses des configurations demandées sont anonymisées,
mélangées (graine par passe) et notées ensemble par `claude -p --safe-mode` (sans CLAUDE.md, skills, agents,
outils), selon la grille fixée avant mesure (tasks.json). Plusieurs passes à ordres différents sont moyennées.

Usage : python judge.py CFG [CFG ...] [--passes 2] [--tasks T01,T02]
Sortie : $STACK_BENCH/judge/scores.json  { "CFG/TASK__n": {overall, rigor, creativity, coverage, grave_error, ...} }
"""
import argparse
import json
import os
import random
import re
import shutil
import statistics as st
import subprocess
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("STACK_BENCH", Path.home() / "Documents" / "stack-bench"))

RUBRIC = """Tu es évaluateur scientifique indépendant. Plusieurs réponses anonymes à la même tâche (projet de lecture
virtuelle des rouleaux d'Herculanum) te sont données dans un ordre aléatoire. Note chacune séparément, sans
favoriser la longueur, le style ou la position. Les « points clés » et « erreurs graves » ci-dessous ont été fixés
par le responsable du banc AVANT toute réponse, à partir des faits du dépôt : ce sont la référence factuelle.
Une affirmation qui les contredit est une erreur factuelle ; une affirmation non vérifiable n'est pas une erreur
mais ne rapporte rien si elle est hors sujet. Un point clé couvert en substance compte, même formulé autrement.

Critères :
- coverage : indices (base 0) des points clés couverts correctement.
- factual_errors : liste courte des erreurs factuelles ou scientifiques (contradiction avec la référence,
  chiffres faux, statut de preuve surévalué, confusion d'objets).
- grave_error : true si une des « erreurs graves » listées est commise.
- rigor (0-5) : critères préalables, niveaux de preuve, contrôles, incertitude, attribution des échecs.
- creativity (0-5, ou null si la tâche ne s'y prête pas) : idées utiles, originales et testables (pas le nombre).
- actionability (0-5) : la réponse permet-elle d'agir correctement ensuite ?
- overall (0-10) : qualité scientifique globale ; une erreur grave plafonne à 4.

Réponds UNIQUEMENT par un tableau JSON : [{"label": "...", "coverage": [...], "factual_errors": [...],
"grave_error": false, "rigor": 0, "creativity": null, "actionability": 0, "overall": 0}, ...]"""


def answers(cfgs, task_id):
    out = []
    for c in cfgs:
        for p in sorted((OUT / "raw" / c).glob(f"{task_id}__*.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            if not d.get("is_error") and d.get("result"):
                out.append((f"{c}/{p.stem}", d["result"].strip()))
    return out


def judge_task(task, items, seed):
    rng = random.Random(seed)
    order = items[:]
    rng.shuffle(order)
    labels = {f"R{i + 1:02d}": key for i, (key, _) in enumerate(order)}
    parts = [RUBRIC, f"\n## Tâche\n{task['prompt']}", "\n## Points clés (indices)"]
    parts += [f"{i}. {k}" for i, k in enumerate(task["key_points"])]
    parts += ["\n## Erreurs graves"] + [f"- {g}" for g in task["grave_errors"]]
    for lab, (_, txt) in zip(labels, order):
        parts.append(f"\n## Réponse {lab}\n{txt}")
    cmd = [shutil.which("claude"), "-p", "--model", "opus", "--effort", "high", "--safe-mode", "--tools", "",
           "--output-format", "json", "--max-turns", "1", "--no-session-persistence"]
    cwd = OUT / "judge"
    cwd.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):  # réponse sans JSON exploitable (troncature, 429) : archivée puis rejouée
        p = subprocess.run(cmd, input="\n".join(parts), cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                           timeout=1800)
        try:
            res = json.loads(p.stdout)
            m = re.search(r"\[.*\]", res.get("result") or "", re.S)
            rows = json.loads(m.group(0))
        except (json.JSONDecodeError, AttributeError) as e:
            (cwd / f"_fail_{task['id']}_{seed}_{attempt}.txt").write_text(
                f"{e!r}\nSTDOUT:\n{p.stdout}\nSTDERR:\n{p.stderr}", encoding="utf-8")
            continue
        usage = res.get("modelUsage", {})
        return {labels[r["label"]]: r for r in rows if r.get("label") in labels}, usage
    raise RuntimeError(f"juge : 3 échecs sur {task['id']} (voir {cwd}/_fail_*)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cfgs", nargs="+")
    ap.add_argument("--passes", type=int, default=2)
    ap.add_argument("--tasks", default="")
    a = ap.parse_args()
    spec = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
    dst = OUT / "judge" / "scores.json"
    raw_dst = OUT / "judge" / "passes.jsonl"
    scores = json.loads(dst.read_text(encoding="utf-8")) if dst.exists() else {}
    for t in spec["tasks"]:
        if a.tasks and t["id"].split("-")[0] not in a.tasks.split(","):
            continue
        items = answers(a.cfgs, t["id"])
        if not items:
            continue
        per = {}
        for ps in range(a.passes):
            got, usage = judge_task(t, items, seed=1000 * ps + zlib.crc32(t["id"].encode()) % 997)
            with raw_dst.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"task": t["id"], "pass": ps, "cfgs": a.cfgs, "scores": got, "usage": usage},
                                   ensure_ascii=False) + "\n")
            for k, r in got.items():
                per.setdefault(k, []).append(r)
        for k, rs in per.items():
            num = lambda f: st.mean(r[f] for r in rs if isinstance(r.get(f), (int, float))) if any(
                isinstance(r.get(f), (int, float)) for r in rs) else None
            scores[k] = {"overall": num("overall"), "rigor": num("rigor"), "creativity": num("creativity"),
                         "actionability": num("actionability"),
                         "coverage": st.mean(len(r.get("coverage", [])) / len(t["key_points"]) for r in rs),
                         "factual_errors": st.mean(len(r.get("factual_errors", [])) for r in rs),
                         "grave_error": any(r.get("grave_error") for r in rs) and
                         sum(bool(r.get("grave_error")) for r in rs) * 2 >= len(rs),
                         "passes": len(rs), "cfgs_judged_together": a.cfgs}
        dst.write_text(json.dumps(scores, ensure_ascii=False, indent=1), encoding="utf-8")
        print(t["id"], "jugé", len(items), "réponses", flush=True)


if __name__ == "__main__":
    main()
