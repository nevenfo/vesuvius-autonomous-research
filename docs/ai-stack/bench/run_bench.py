"""Banc A/B/C/D de la stack locale : exécute les tâches de tasks.json avec `claude -p` dans un worktree
détaché au commit de la configuration, sans la grille d'évaluation (docs/ai-stack supprimé du worktree).

Usage : python run_bench.py CFG COMMIT [--tasks T01,T02] [--trials 2] [--jobs 3] [--extra "--flag val"]
Sorties brutes (privées, hors Git) : $STACK_BENCH (défaut ~/Documents/stack-bench)/raw/CFG/<task>__<n>.json
"""
import argparse
import concurrent.futures as cf
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

# worktrees locaux d'un dépôt sur partage réseau : propriétaire différent → safe.directory via env (équivaut à -c)
os.environ.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="safe.directory", GIT_CONFIG_VALUE_0="*")

HERE = Path(__file__).resolve().parent
REPO = Path(subprocess.check_output(["git", "-C", str(HERE), "rev-parse", "--show-toplevel"], text=True).strip())
OUT = Path(os.environ.get("STACK_BENCH", Path.home() / "Documents" / "stack-bench"))
WT_ROOT = Path.home() / "vesuvius-work" / "wt"
BASE_FLAGS = ["--model", "opus", "--effort", "high", "--output-format", "stream-json", "--verbose", "--max-turns", "40",
              "--no-session-persistence", "--permission-mode", "bypassPermissions",
              "--disallowedTools", "Edit", "Write", "NotebookEdit", "--max-budget-usd", "6"]


def worktree(cfg: str, commit: str) -> Path:
    wt = WT_ROOT / f"bench-{cfg}"
    if wt.exists():
        subprocess.run(["git", "-C", str(wt), "checkout", "-q", "--detach", "-f", commit], check=True)
    else:
        subprocess.run(["git", "-C", str(REPO), "worktree", "add", "-q", "--detach", str(wt), commit], check=True)
    # la grille et le banc ne doivent pas être visibles par la session évaluée
    shutil.rmtree(wt / "docs" / "ai-stack", ignore_errors=True)
    return wt


def run_one(cfg, wt, task, n, preamble, extra):
    dst = OUT / "raw" / cfg / f"{task['id']}__{n}.json"
    if dst.exists():
        if not json.loads(dst.read_text(encoding="utf-8")).get("is_error"):
            return dst, "skip"
        # essai en erreur (quota, API) : archivé hors du jugement puis relancé
        err = dst.parent / "_errors"
        err.mkdir(exist_ok=True)
        dst.replace(err / f"{dst.stem}.{int(time.time())}.json")
    dst.parent.mkdir(parents=True, exist_ok=True)
    prompt = f"{preamble}\n\nTâche : {task['prompt']}"
    cmd = [shutil.which("claude"), "-p", *BASE_FLAGS, *extra]
    t0 = time.time()
    p = subprocess.run(cmd, input=prompt, cwd=wt, capture_output=True, text=True, encoding="utf-8", timeout=3600)
    data, tools = None, []
    for line in p.stdout.splitlines():  # stream-json : événements + résultat final (mêmes champs que json)
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "result":
            data = ev
        for c in (ev.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                inp = c.get("input") or {}
                tools.append(c["name"] + (f":{inp.get('skill') or inp.get('subagent_type') or ''}"
                                          if c["name"] in ("Skill", "Agent", "Task") else ""))
    if data is None:
        data = {"is_error": True, "raw_stdout": p.stdout[-4000:], "stderr": p.stderr[-4000:]}
    data["_tools"] = tools
    data["_bench"] = {"cfg": cfg, "task": task["id"], "trial": n, "wall_s": round(time.time() - t0, 1),
                      "commit": subprocess.check_output(["git", "-C", str(wt), "rev-parse", "HEAD"], text=True).strip(),
                      "extra": extra}
    dst.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return dst, "error" if data.get("is_error") else "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cfg")
    ap.add_argument("commit")
    ap.add_argument("--tasks", default="")
    ap.add_argument("--trials", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--extra", default="")
    a = ap.parse_args()
    spec = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
    tasks = [t for t in spec["tasks"] if not a.tasks or t["id"].split("-")[0] in a.tasks.split(",")]
    wt = worktree(a.cfg, a.commit)
    extra = shlex.split(a.extra)
    jobs = [(t, n) for n in range(1, a.trials + 1) for t in tasks]
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(run_one, a.cfg, wt, t, n, spec["preamble"], extra) for t, n in jobs]
        for f in cf.as_completed(futs):
            dst, st = f.result()
            print(st, dst.name, flush=True)


if __name__ == "__main__":
    sys.exit(main())
