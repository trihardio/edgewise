#!/usr/bin/env python3
"""Generate the n8n-style Agent Canvas: ``docs/agent-canvas.html``.

Reads agents/, workflows/ and config/tools.yaml (via the registry) and lays every bot,
workflow and the orchestrator out as a node graph: trigger → router → agents → merge → respond,
with Model / Tools / Memory / Output-parser sub-nodes hanging off each agent on dashed lines.

    python scripts/agent_canvas.py
    python scripts/agent_canvas.py --abs-root "/Users/you/path/to/Edgewise"   # for vscode:// links

Read-only view. You still edit the YAML/markdown (each node links to its file); the editable
drag-and-drop version is the Agent Studio planned for the React UI.
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from edgewise.core.registry import SELF, Bot, Registry, Workflow  # noqa: E402

TEMPLATE = ROOT / "scripts" / "templates" / "agent_canvas.html"
OUT = ROOT / "docs" / "agent-canvas.html"

COL, SLOT, X0, Y0 = 280, 128, 80, 140
SIZES = {
    "trigger": (96, 96), "agent": (220, 84), "sub": (220, 84), "bot": (220, 84),
    "workflow": (220, 84), "vault": (220, 84), "router": (104, 110), "merge": (80, 80),
    "gate": (96, 96), "output": (96, 96),
    "model": (66, 66), "memory": (66, 66), "parser": (66, 66), "tool": (56, 56),
}
MODEL_LABEL = {"sonnet": "Claude Sonnet", "opus": "Claude Opus", "haiku": "Claude Haiku"}
ATTACH_KINDS = ("model", "memory", "parser", "tool")


def is_memory_tool(t: str) -> bool:
    return t.startswith("vault.")


class Canvas:
    def __init__(self, reg: Registry, cid: str, group: str, title: str, subtitle: str, file: str):
        self.reg = reg
        self.data: dict[str, Any] = {"id": cid, "group": group, "title": title,
                                     "subtitle": subtitle, "file": file, "nodes": [], "edges": []}
        self._n = 0
        self._attach: dict[tuple[str, str], dict[str, Any]] = {}

    # ── nodes & edges ────────────────────────────────────────
    def node(self, kind: str, label: str, col: float, row: float, *, h: int | None = None,
             **info: Any) -> str:
        self._n += 1
        nid = f"n{self._n}"
        w, hh = SIZES[kind]
        hh = h or hh
        cx, cy = X0 + col * COL + 110, Y0 + row * SLOT
        self.data["nodes"].append({"id": nid, "kind": kind, "label": label,
                                   "x": round(cx - w / 2), "y": round(cy - hh / 2), "w": w, "h": hh,
                                   "info": {k: v for k, v in info.items() if v not in (None, "", [], {})}})
        return nid

    def edge(self, a: str, b: str, kind: str = "main", **kw: Any) -> None:
        self.data["edges"].append({"from": a, "to": b, "type": kind, **kw})

    def connect(self, prev: list[tuple[str, dict]], entries: list[str]) -> None:
        for src, extra in prev:
            for dst in entries:
                self.edge(src, dst, **extra)

    # ── attachments (model / tools / memory / parser) ────────
    def attach(self, node_id: str, *, model: str | None = None, tools: list[str] | None = None,
               memory: bool = False, parser: bool = False) -> None:
        if model:
            self._use("model", model, node_id, MODEL_LABEL.get(model, model),
                      {"model": model, "note": "Set per agent in agent.yaml (model:) or subagent frontmatter."})
        for t in tools or []:
            if is_memory_tool(t):
                memory = True
                continue
            tool = self.reg.tools.get(t)
            self._use("tool", t, node_id, t, {"description": tool.desc if tool else "UNDECLARED TOOL",
                                              "impl": tool.impl if tool else None,
                                              "status": tool.status if tool else None,
                                              "markets": tool.markets if tool else None,
                                              "file": "config/tools.yaml"})
        if memory:
            self._use("memory", "vault", node_id, "Obsidian vault",
                      {"description": "Second brain: reads context, writes research, plans, reports.",
                       "file": "vault/00-System/How Claude Uses This Vault.md"})
        if parser:
            self._use("parser", "json", node_id, "JSON output",
                      {"description": "Structured output schema defined at the end of each subagent prompt."})

    def _use(self, kind: str, key: str, node_id: str, label: str, info: dict) -> None:
        slot = self._attach.setdefault((kind, key), {"kind": kind, "label": label, "info": info, "users": []})
        slot["users"].append(node_id)

    def layout_attachments(self) -> None:
        if not self._attach:
            return
        nodes = {n["id"]: n for n in self.data["nodes"]}
        bottom = max(n["y"] + n["h"] for n in nodes.values())
        order = {k: i for i, k in enumerate(ATTACH_KINDS)}
        items = []
        for (kind, _), slot in self._attach.items():
            xs = [nodes[u]["x"] + nodes[u]["w"] / 2 for u in slot["users"]]
            items.append((sum(xs) / len(xs), order[kind], slot))
        items.sort(key=lambda t: (t[1] != 0, t[0]))  # models first, then by position
        rows: dict[int, float] = {0: -1e9, 1: -1e9}
        for desired, _, slot in sorted(items, key=lambda t: t[0]):
            row = 0 if slot["kind"] != "tool" else 1
            x = max(desired, rows[row] + (120 if row else 150))
            rows[row] = x
            w, h = SIZES[slot["kind"]]
            y = bottom + (130 if row == 0 else 270)
            self._n += 1
            aid = f"n{self._n}"
            info = dict(slot["info"])
            info["used_by"] = [nodes[u]["label"] for u in slot["users"]]
            self.data["nodes"].append({"id": aid, "kind": slot["kind"], "label": slot["label"],
                                       "x": round(x - w / 2), "y": round(y), "w": w, "h": h,
                                       "info": info, "layer": slot["kind"]})
            for u in slot["users"]:
                self.edge(u, aid, "attach", attach=slot["kind"], layer=slot["kind"])


# ── info helpers ─────────────────────────────────────────────
def excerpt(text: str, n: int = 900) -> str:
    text = text.strip()
    return text if len(text) <= n else text[:n].rstrip() + "\n…"


def bot_info(bot: Bot, **extra: Any) -> dict[str, Any]:
    return {"type": "Bot", "bot": bot.id, "description": bot.role, "model": bot.model,
            "file": str(bot.path.relative_to(ROOT)), "inputs": bot.inputs,
            "subagents": list(bot.subagents), "link": f"bot:{bot.id}", **extra}


def sub_info(bot: Bot, name: str, reg: Registry, **extra: Any) -> dict[str, Any]:
    s = bot.subagents[name]
    return {"type": f"Subagent of {bot.name}", "description": s.description, "model": s.model,
            "tools": [{"id": t, "desc": reg.tools[t].desc if t in reg.tools else "UNDECLARED"} for t in s.tools],
            "file": str(s.path.relative_to(ROOT)), "prompt": excerpt(s.prompt), **extra}


# ── bot canvas ───────────────────────────────────────────────
def _stages(steps: list[dict]) -> list[list[dict]]:
    stages: list[list[dict]] = []
    for step in steps:
        if step.get("when") and stages and all(s.get("when") for s in stages[-1]):
            stages[-1].append(step)
        else:
            stages.append([step])
    return stages


def bot_canvas(reg: Registry, bot: Bot) -> dict[str, Any]:
    c = Canvas(reg, f"bot:{bot.id}", "Bots", bot.name, bot.role, str(bot.path.relative_to(ROOT)))
    trig = c.node("trigger", f"When {bot.id} is called", 0, 0, icon="bolt",
                  type="Trigger", inputs=bot.inputs,
                  description="Called by the orchestrator, a workflow, or directly by you.")
    lead_done = False

    def place(step: dict, col: int, center: float) -> tuple[list[str], str, int]:
        nonlocal lead_done
        name = step.get("step", "")
        if "parallel" in step:
            refs = step["parallel"]
            ids = []
            for k, r in enumerate(refs):
                nid = c.node("sub", r, col, center - (len(refs) - 1) / 2 + k,
                             **sub_info(bot, r, reg, step=name))
                s = bot.subagents[r]
                c.attach(nid, model=s.model, tools=s.tools, parser="```json" in s.prompt)
                ids.append(nid)
            m = c.node("merge", "Merge", col + 1, center, type="Merge",
                       description=f"Waits for all of: {', '.join(refs)}", step=name)
            for nid in ids:
                c.edge(nid, m)
            return ids, m, 2
        run = step.get("run")
        if run == SELF:
            nid = c.node("agent", f"Lead · {name}", col, center, type="Lead agent", step=name, bot=bot.id,
                         note=step.get("note"), description=bot.role, model=bot.model,
                         tools=[{"id": t, "desc": reg.tools[t].desc if t in reg.tools else "UNDECLARED"}
                                for t in bot.tools],
                         file=str(bot.prompt_path.relative_to(ROOT)),
                         prompt=excerpt(bot.prompt_path.read_text(encoding="utf-8"))
                         if bot.prompt_path.exists() else None)
            if not lead_done:
                c.attach(nid, model=bot.model, tools=bot.tools, memory=bool(bot.reads_vault))
                lead_done = True
            return [nid], nid, 1
        s = bot.subagents.get(run)
        nid = c.node("sub", str(run), col, center, **(sub_info(bot, run, reg, step=name, note=step.get("note"))
                                                      if s else {"description": "UNKNOWN SUBAGENT"}))
        if s:
            c.attach(nid, model=s.model, tools=s.tools, parser="```json" in s.prompt)
        return [nid], nid, 1

    col, prev = 1, [(trig, {})]
    for stage in _stages(bot.workflow):
        if len(stage) > 1 or stage[0].get("when"):
            heights = [len(s["parallel"]) if "parallel" in s else 1 for s in stage]
            r = c.node("router", "Route by condition", col, 0, h=max(110, 30 * len(stage) + 30),
                       type="Switch", description="Runs the branch whose condition matches the inputs.",
                       conditions=[f"{i}: {s.get('when')} → {s.get('step')}" for i, s in enumerate(stage)])
            c.connect(prev, [r])
            y, exits, width = -(sum(heights) - 1) / 2, [], 0
            for k, (step, hgt) in enumerate(zip(stage, heights)):
                entries, exit_, w = place(step, col + 1, y + (hgt - 1) / 2)
                for e in entries:
                    c.edge(r, e, port=k, ports=len(stage), label=str(step.get("when")))
                exits.append((exit_, {}))
                width, y = max(width, w), y + hgt
            prev, col = exits, col + 1 + width
        else:
            entries, exit_, w = place(stage[0], col, 0)
            c.connect(prev, entries)
            prev, col = [(exit_, {})], col + w
    out = c.node("output", "Respond", col, 0, icon="out", type="Output",
                 outputs=[str(o) for o in bot.outputs])
    c.connect(prev, [out])
    c.layout_attachments()
    return c.data


# ── workflow canvas ──────────────────────────────────────────
def ref_node(c: Canvas, reg: Registry, ref: str, col: float, row: float, step: str) -> str:
    if "." in ref:
        bot_id, sub = ref.split(".", 1)
        bot = reg.bots[bot_id]
        return c.node("sub", f"{bot.name} · {sub}", col, row,
                      **sub_info(bot, sub, reg, step=step, link=f"bot:{bot_id}"))
    bot = reg.bots[ref]
    return c.node("bot", bot.name, col, row, **bot_info(bot, step=step))


def workflow_canvas(reg: Registry, wf: Workflow) -> dict[str, Any]:
    c = Canvas(reg, f"workflow:{wf.id}", "Workflows", wf.name, wf.description,
               str(wf.path.relative_to(ROOT)))
    trig_label = f"Schedule · {wf.schedule}" if wf.schedule else "Run manually"
    trig = c.node("trigger", trig_label, 0, 0, icon="clock" if wf.schedule else "bolt",
                  type="Trigger", inputs=wf.inputs)
    entry_of: dict[str, list[str]] = {}
    exit_of: dict[str, tuple[str, dict]] = {}
    pending_fail: list[tuple[str, str]] = []
    col, prev_id = 1, None
    for step in wf.steps:
        sid = step["id"]
        if "gate" in step:
            g = c.node("gate", "IF", col, 0, type="Gate", condition=step["gate"],
                       on_fail=step.get("on_fail"),
                       description="Continues on true; on false jumps to on_fail (or stops).")
            entries, exit_, w = [g], (g, {"port": 0, "ports": 2, "label": "true"}), 1
            if step.get("on_fail"):
                pending_fail.append((g, step["on_fail"]))
        elif "parallel" in step:
            refs, ids = step["parallel"], []
            for k, r in enumerate(refs):
                ids.append(ref_node(c, reg, r, col, -(len(refs) - 1) / 2 + k, sid))
            m = c.node("merge", "Merge", col + 1, 0, type="Merge", description=f"Waits for step '{sid}'")
            for nid in ids:
                c.edge(nid, m)
            entries, exit_, w = ids, (m, {}), 2
        else:
            nid = ref_node(c, reg, step["run"], col, 0, sid)
            entries, exit_, w = [nid], (nid, {}), 1
        needs = step.get("needs") or ([prev_id] if prev_id else [])
        c.connect([exit_of[n] for n in needs] if needs else [(trig, {})], entries)
        entry_of[sid], exit_of[sid] = entries, exit_
        prev_id, col = sid, col + w
    for g, target in pending_fail:
        for e in entry_of.get(target, []):
            c.edge(g, e, "fail", port=1, ports=2, label="false")
    out = c.node("output", "Output", col, 0, icon="out", type="Output", outputs=[str(wf.output)])
    if prev_id:
        c.connect([exit_of[prev_id]], [out])
    return c.data


# ── overview canvas ──────────────────────────────────────────
def overview_canvas(reg: Registry) -> dict[str, Any]:
    orch = reg.bots["orchestrator"]
    c = Canvas(reg, "overview", "Overview", "Overview · Orchestrator",
               "Every request enters here, is classified, routed to a workflow or bot, then answered and remembered.",
               str(orch.path.relative_to(ROOT)))
    trig = c.node("trigger", "When you ask", 0, 0, icon="chat", type="Trigger",
                  description="Chat, VS Code, the UI, a schedule, or a TradingView webhook.")
    cls = c.node("agent", "Classify request", 1, 0, type="Lead agent", bot="orchestrator", description=orch.role,
                 model=orch.model, file=str(orch.prompt_path.relative_to(ROOT)),
                 prompt=excerpt(orch.prompt_path.read_text(encoding="utf-8")))
    c.attach(cls, model=orch.model, tools=orch.tools, memory=True, parser=True)
    c.edge(trig, cls)
    routes = orch.routes
    r = c.node("router", "Route by intent", 2, 0, h=max(110, 30 * len(routes) + 30), type="Switch",
               file=str(orch.path.relative_to(ROOT)),
               description="Edit routes in agents/orchestrator/agent.yaml → routes.",
               conditions=[f"{i}: {rt.get('intent')} → {rt.get('to')}" for i, rt in enumerate(routes)])
    c.edge(cls, r)
    targets = []
    for k, rt in enumerate(routes):
        row = -(len(routes) - 1) / 2 + k
        kind, _, tid = str(rt.get("to")).partition(":")
        if kind == "workflow" and tid in reg.workflows:
            wf = reg.workflows[tid]
            nid = c.node("workflow", wf.name, 3, row, type="Workflow", description=wf.description,
                         file=str(wf.path.relative_to(ROOT)), link=f"workflow:{tid}",
                         steps=[s.get("id") for s in wf.steps])
        elif kind == "bot" and tid in reg.bots:
            nid = c.node("bot", reg.bots[tid].name, 3, row, **bot_info(reg.bots[tid]))
        else:
            nid = c.node("vault", "Answer from vault", 3, row, type="Knowledge",
                         description="Concept questions are answered from vault/10-Strategies.",
                         file="vault/Home.md")
        c.edge(r, nid, port=k, ports=len(routes), label=str(rt.get("intent")))
        targets.append(nid)
    ans = c.node("agent", "Write answer memo", 4, 0, type="Lead agent", bot="orchestrator", model=orch.model,
                 description="Verdict first, evidence after, risks last.",
                 file=str(orch.prompt_path.relative_to(ROOT)))
    for t in targets:
        c.edge(t, ans)
    mk = c.node("sub", "memory-keeper", 5, 0, **sub_info(orch, "memory-keeper", reg))
    c.attach(mk, model=orch.subagents["memory-keeper"].model,
             tools=orch.subagents["memory-keeper"].tools)
    c.edge(ans, mk)
    out = c.node("output", "Respond", 6, 0, icon="out", type="Output", outputs=["final memo"])
    c.edge(mk, out)
    c.layout_attachments()
    return c.data


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--abs-root", default=str(ROOT), help="absolute project path for vscode:// links")
    args = ap.parse_args()
    reg = Registry.load(ROOT)
    canvases = [overview_canvas(reg)]
    canvases += [bot_canvas(reg, b) for b in reg.bots.values()]
    canvases += [workflow_canvas(reg, w) for w in reg.workflows.values()]
    avatars = {}
    for b in reg.bots.values():  # pixel-art sprites from ui/assets/bots/<id>.png, once they exist
        p = ROOT / b.avatar
        if b.avatar and p.is_file() and p.suffix.lower() in {".png", ".gif", ".webp"}:
            mime = "image/" + p.suffix.lower().lstrip(".")
            avatars[b.id] = f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()
    payload = {"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
               "root": args.abs_root, "canvases": canvases, "avatars": avatars}
    blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*__DATA__*/{}", blob)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} · {len(canvases)} canvases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
