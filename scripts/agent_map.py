#!/usr/bin/env python3
"""Validate the agent framework and generate ``vault/00-System/Agent Map.md``.

    python scripts/agent_map.py          # validate + write the map
    python scripts/agent_map.py --check  # validate only (exit 1 on errors)

The map uses Mermaid, which renders natively in Obsidian and in VS Code
(with the "Markdown Preview Mermaid Support" extension).
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from edgewise.core.registry import SELF, Bot, Registry, Workflow, step_refs  # noqa: E402

OUT = ROOT / "vault" / "00-System" / "Agent Map.md"


# ── helpers ──────────────────────────────────────────────────
def nid(*parts: str) -> str:
    return "_".join(re.sub(r"[^A-Za-z0-9]", "_", str(p)) for p in parts)


def q(text: str) -> str:
    return '"' + str(text).replace('"', "'") + '"'


def cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def ref_label(reg: Registry, ref: str) -> str:
    if "." in ref:
        bot_id, sub = ref.split(".", 1)
        bot = reg.bots.get(bot_id)
        return f"{bot.name if bot else bot_id} · {sub}"
    bot = reg.bots.get(ref)
    return bot.name if bot else ref


def ref_node(reg: Registry, node_id: str, ref: str) -> str:
    label = q(ref_label(reg, ref))
    if "." in ref:
        return f"{node_id}[{label}]"
    return f"{node_id}[[{label}]]"  # whole bot = subroutine shape


# ── diagrams ─────────────────────────────────────────────────
def overview(reg: Registry) -> list[str]:
    out = ["```mermaid", "flowchart LR", '  you(["You"])']
    orch = reg.bots.get("orchestrator")
    if orch:
        out.append("  orchestrator{{" + q(f"{orch.name} · {orch.model}") + "}}")
        out.append("  you --> orchestrator")
        targets = orch.delegates_to
    else:
        targets = list(reg.bots)
    for b in targets:
        bot = reg.bots[b]
        label = f"{bot.name}<br/>{len(bot.subagents)} subagents · {bot.model}"
        style = "" if bot.enabled else ":::disabled"
        out.append(f"  {nid(b)}[{q(label)}]{style}")
        out.append(f"  {'orchestrator' if orch else 'you'} --> {nid(b)}")
    out += ["  classDef disabled fill:#eee,stroke:#bbb,color:#999", "```"]
    return out


def full_map(reg: Registry) -> list[str]:
    out = ["```mermaid", "flowchart LR"]
    orch = reg.bots.get("orchestrator")
    for bot in reg.bots.values():
        sg = nid("sg", bot.id)
        out.append(f"  subgraph {sg}[{q(f'{bot.name} · {bot.model}')}]")
        out.append("    direction TB")
        for sub in bot.subagents.values():
            out.append(f"    {nid(bot.id, sub.name)}[{q(f'{sub.name} · {sub.model}')}]")
        out.append("  end")
    if orch:
        for b in orch.delegates_to:
            out.append(f"  {nid('sg', 'orchestrator')} --> {nid('sg', b)}")
    out.append("```")
    return out


def _stages(steps: list[dict]) -> list[list[tuple[int, dict]]]:
    """Group consecutive conditional (`when:`) steps into one branching stage."""
    stages: list[list[tuple[int, dict]]] = []
    for i, step in enumerate(steps):
        if step.get("when") and stages and all(s.get("when") for _, s in stages[-1]):
            stages[-1].append((i, step))
        else:
            stages.append([(i, step)])
    return stages


def bot_flow(bot: Bot) -> list[str]:
    out = ["```mermaid", "flowchart TD", f'  {nid(bot.id, "in")}(["inputs"])']
    stage_nodes: list[list[str]] = [[nid(bot.id, "in")]]
    for stage in _stages(bot.workflow):
        nodes = []
        for i, step in stage:
            sid = nid(bot.id, "s", str(i))
            name = step.get("step", f"step {i}")
            when = f"<br/>when {step['when']}" if step.get("when") else ""
            if "parallel" in step:
                out.append(f"  subgraph {sid}[{q(f'{name} (parallel){when}')}]")
                for r in step["parallel"]:
                    out.append(f"    {nid(bot.id, 's', str(i), r)}[{q(r)}]")
                out.append("  end")
            elif step.get("run") == SELF:
                out.append(f"  {sid}({q(f'{name} · lead{when}')})")
            else:
                out.append(f"  {sid}[{q(f'{name}: {step.get('run')}{when}')}]")
            nodes.append(sid)
        for prev in stage_nodes[-1]:
            for node in nodes:
                out.append(f"  {prev} --> {node}")
        stage_nodes.append(nodes)
    end = nid(bot.id, "out")
    out.append(f'  {end}(["outputs"])')
    for prev in stage_nodes[-1]:
        out.append(f"  {prev} --> {end}")
    out.append("```")
    return out


def workflow_flow(reg: Registry, wf: Workflow) -> list[str]:
    start, end = nid(wf.id, "start"), nid(wf.id, "end")
    out = ["```mermaid", "flowchart TD", f"  {start}([{q(wf.trigger + (': ' + wf.schedule if wf.schedule else ''))}])"]
    ids = [s.get("id") for s in wf.steps]
    gates = {s["id"] for s in wf.steps if "gate" in s}
    for i, step in enumerate(wf.steps):
        sid = nid(wf.id, step["id"])
        if "gate" in step:
            out.append(f"  {sid}{{{q('gate: ' + str(step['gate']))}}}")
        elif "parallel" in step:
            out.append(f"  subgraph {sid}[{q(step['id'] + ' (parallel)')}]")
            for r in step["parallel"]:
                out.append("    " + ref_node(reg, nid(wf.id, step["id"], r), r))
            out.append("  end")
        else:
            out.append("  " + ref_node(reg, sid, step["run"]))
        needs = step.get("needs") or ([ids[i - 1]] if i > 0 else [])
        if not needs:
            out.append(f"  {start} --> {sid}")
        for n in needs:
            arrow = "-- pass -->" if n in gates else "-->"
            out.append(f"  {nid(wf.id, n)} {arrow} {sid}")
        if "gate" in step and step.get("on_fail"):
            out.append(f"  {sid} -. fail .-> {nid(wf.id, step['on_fail'])}")
    if wf.steps:
        out.append(f'  {end}(["output"])')
        out.append(f"  {nid(wf.id, wf.steps[-1]['id'])} --> {end}")
    out.append("```")
    return out


# ── document ─────────────────────────────────────────────────
def render(reg: Registry, issues: list) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    n_sub = sum(len(b.subagents) for b in reg.bots.values())
    L: list[str] = [
        "---",
        "type: system",
        "generated: true",
        f"generated_at: {now}",
        "tags: [system, agents]",
        "---",
        "# Agent Map",
        "",
        "> [!warning] Generated by `make map`. Don't edit this note.",
        "> Edit `agents/`, `workflows/` and `config/tools.yaml`, then run `make map` again.",
        "",
        f"**{len(reg.bots)} bots · {n_sub} subagents · {len(reg.workflows)} workflows · {len(reg.tools)} tools**",
        "",
        "## Contents",
        "- [[#Overview]] · [[#Full map]] · [[#Bots]] · [[#Workflows]] · [[#Tool matrix]] · [[#Validation]]",
        "",
        "## Overview",
        *overview(reg),
        "",
        "| Bot | Model | Subagents | Own tools | File |",
        "|---|---|---|---|---|",
    ]
    for bot in reg.bots.values():
        L.append(
            f"| [[#{bot.name}]] | {bot.model} | {len(bot.subagents)} | "
            f"{cell(', '.join(f'`{t}`' for t in bot.tools))} | `{bot.path.relative_to(ROOT)}` |"
        )
    L += ["", "## Full map", *full_map(reg), "", "## Bots", ""]

    for bot in reg.bots.values():
        L += [f"### {bot.name}", "", f"`{bot.id}` · model **{bot.model}** · "
              f"{'enabled' if bot.enabled else '**disabled**'}", "", f"> {bot.role}", ""]
        if bot.inputs:
            L.append("**Inputs:** " + ", ".join(f"`{k}`={v}" for k, v in bot.inputs.items()))
            L.append("")
        L += bot_flow(bot)
        L += ["", "| Step | Runs | When | Note |", "|---|---|---|---|"]
        for s in bot.workflow:
            L.append(f"| {cell(s.get('step', ''))} | {cell(', '.join(step_refs(s)))} | "
                     f"{cell(s.get('when', ''))} | {cell(s.get('note', ''))} |")
        L += ["", "| Subagent | Model | Job | Tools |", "|---|---|---|---|"]
        for sub in bot.subagents.values():
            L.append(f"| `{sub.name}` | {sub.model} | {cell(sub.description)} | "
                     f"{cell(', '.join(f'`{t}`' for t in sub.tools))} |")
        if bot.outputs:
            L += ["", "**Outputs:** " + "; ".join(cell(o) for o in bot.outputs)]
        L.append("")

    L += ["## Workflows", ""]
    for wf in reg.workflows.values():
        trig = wf.trigger + (f" ({wf.schedule})" if wf.schedule else "")
        L += [f"### {wf.name}", "", f"`{wf.id}` · trigger **{trig}**", "", f"> {wf.description}", ""]
        if wf.inputs:
            L += ["**Inputs:** " + ", ".join(f"`{k}`={v}" for k, v in wf.inputs.items()), ""]
        L += workflow_flow(reg, wf)
        if wf.output:
            L += ["", f"**Output:** {cell(wf.output)}"]
        L.append("")

    L += ["## Tool matrix", "", "| Tool | Status | Markets | Used by |", "|---|---|---|---|"]
    for tid, users in sorted(reg.tool_usage().items()):
        t = reg.tools.get(tid)
        status = t.status if t else "**UNDECLARED**"
        markets = ", ".join(t.markets) if t else ""
        L.append(f"| `{tid}` | {status} | {markets} | {cell(', '.join(users) or '—')} |")

    L += ["", "## Validation", ""]
    if not issues:
        L.append("No issues.")
    else:
        for level in ("error", "warning", "info"):
            items = [i for i in issues if i.level == level]
            if items:
                L.append(f"**{level.title()}s ({len(items)})**")
                L += [f"- `{i.where}`: {i.message}" for i in items]
                L.append("")
    return "\n".join(L).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="validate only, don't write")
    args = ap.parse_args()

    reg = Registry.load(ROOT)
    issues = reg.validate()
    errors = [i for i in issues if i.level == "error"]
    for i in issues:
        if i.level != "info":
            print(i)

    if not args.check:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(render(reg, issues), encoding="utf-8")
        print(f"wrote {OUT.relative_to(ROOT)}")

    n_sub = sum(len(b.subagents) for b in reg.bots.values())
    print(f"{len(reg.bots)} bots · {n_sub} subagents · {len(reg.workflows)} workflows · "
          f"{len(reg.tools)} tools · {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
