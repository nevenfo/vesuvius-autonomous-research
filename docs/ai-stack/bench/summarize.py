"""Agrège les sorties brutes du banc : tokens réels (modelUsage, sous-agents inclus), coût estimé client,
durée, tours, sous-agents, skills invoqués, et scores du juge s'ils existent.

Usage : python summarize.py [CFG ...] [--md]
"""
import json
import os
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

OUT = Path(os.environ.get("STACK_BENCH", Path.home() / "Documents" / "stack-bench"))


def tokens(d):
    tot = defaultdict(int)
    for m, v in (d.get("modelUsage") or {}).items():
        short = m.split("-")[1] if m.startswith("claude-") else m
        tot[f"in_{short}"] += v.get("inputTokens", 0) + v.get("cacheReadInputTokens", 0) + v.get("cacheCreationInputTokens", 0)
        tot[f"out_{short}"] += v.get("outputTokens", 0)
        tot["in"] += v.get("inputTokens", 0) + v.get("cacheReadInputTokens", 0) + v.get("cacheCreationInputTokens", 0)
        tot["uncached_in"] += v.get("inputTokens", 0) + v.get("cacheCreationInputTokens", 0)
        tot["out"] += v.get("outputTokens", 0)
    return tot


def load(cfg):
    rows = []
    for p in sorted((OUT / "raw" / cfg).glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        t = tokens(d)
        sa = d.get("subagent_stats") or {}
        rows.append({"task": d["_bench"]["task"], "trial": d["_bench"]["trial"], "err": bool(d.get("is_error")),
                     "cost": d.get("total_cost_usd") or 0, "wall": d["_bench"]["wall_s"], "turns": d.get("num_turns") or 0,
                     "sub": sa.get("spawned", 0), "sub_types": sa.get("by_type", {}),
                     "skills": sorted({x for x in d.get("_tools", []) if x.startswith(("Skill:", "Agent:", "Task:"))}), **t})
    return rows


def judge_scores():
    p = OUT / "judge" / "scores.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def main():
    md = "--md" in sys.argv
    cfgs = [a for a in sys.argv[1:] if not a.startswith("--")] or sorted(x.name for x in (OUT / "raw").iterdir())
    js = judge_scores()
    hdr = "| cfg | n | err | in tok moy | in non-cache moy | out moy | coût moy $ | durée moy s | tours moy | sous-agents | score juge moy | erreurs graves |"
    print(hdr)
    print("|" + "---|" * hdr.count("|")[:-1] if False else "|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c in cfgs:
        r = [x for x in load(c) if not x["err"]]
        if not r:
            continue
        s = [v for k, v in js.items() if k.startswith(c + "/")]
        sc = f"{st.mean(x['overall'] for x in s):.2f}" if s else "—"
        ge = sum(1 for x in s if x.get("grave_error")) if s else "—"
        print(f"| {c} | {len(r)} | {len(load(c)) - len(r)} | {st.mean(x['in'] for x in r):,.0f} | "
              f"{st.mean(x['uncached_in'] for x in r):,.0f} | {st.mean(x['out'] for x in r):,.0f} | "
              f"{st.mean(x['cost'] for x in r):.3f} | {st.mean(x['wall'] for x in r):.0f} | "
              f"{st.mean(x['turns'] for x in r):.1f} | {sum(x['sub'] for x in r)} | {sc} | {ge} |")
    if not md:
        for c in cfgs:
            print(f"\n## {c}")
            for x in load(c):
                k = f"{c}/{x['task']}__{x['trial']}"
                j = js.get(k, {})
                print(f"{x['task']}#{x['trial']} err={x['err']} in={x['in']:,} out={x['out']:,} ${x['cost']:.2f} "
                      f"{x['wall']:.0f}s turns={x['turns']} sub={x['sub_types'] or 0} {','.join(x['skills'])} score={j.get('overall', '—')}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
