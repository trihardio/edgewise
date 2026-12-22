#!/usr/bin/env python3
"""Generate the n8n-style Agent Canvas: ``docs/agent-canvas.html``.

Reads agents/, workflows/ and config/tools.yaml (via the registry) and lays every bot,
workflow out as a node graph: trigger → agents → merge → respond,
with Model / Tools / Memory / Knowledge / Output-parser sub-nodes hanging off each agent on dashed lines.
Knowledge = the vault notes an agent reads (`knowledge:` plus its tools' `notes:`), one node per note family; the
"Knowledge · Brain → Bots" canvas shows every family, the tools that compute it and the bots that read it.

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
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from edgewise.core.claude_cli import model_label
from edgewise.core.registry import (
    FAMILIES,
    KNOWLEDGE_USES,
    SELF,
    Bot,
    Registry,
    Workflow,
    knowledge_family,
)

TEMPLATE = ROOT / "scripts" / "templates" / "agent_canvas.html"
OUT = ROOT / "docs" / "agent-canvas.html"

COL, SLOT, X0, Y0 = 280, 128, 80, 140
SIZES = {
    "trigger": (96, 96), "agent": (220, 84), "sub": (220, 84), "bot": (220, 84),
    "workflow": (220, 84), "vault": (220, 84), "router": (104, 110), "merge": (80, 80),
    "gate": (96, 96), "output": (96, 96),
    "model": (66, 66), "memory": (66, 66), "parser": (66, 66), "tool": (56, 56), "knowledge": (60, 60),
    "family": (240, 84),
}
ATTACH_KINDS = ("model", "memory", "parser", "tool", "knowledge")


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
    def knowledge(self, node_id: str, agent: Any) -> None:
        """One 📘 node per note family this agent reads; the node lists each note, its use and who reads it."""
        for name, use, via in self.reg.knowledge_of(agent):
            path = self.reg.note_path(name)
            if path is None:
                continue
            fam = knowledge_family(path)
            slot = self._attach.setdefault(("knowledge", fam), {"kind": "knowledge", "label": fam, "users": [],
                                                                "info": {"type": "Knowledge", "notes": {},
                                                                         "uses": KNOWLEDGE_USES}})
            if node_id not in slot["users"]:
                slot["users"].append(node_id)
            n = slot["info"]["notes"].setdefault(name, {"name": name, "use": use, "via": via,
                                                        "file": str(path.relative_to(ROOT)), "users": []})
            label = next(x["label"] for x in self.data["nodes"] if x["id"] == node_id)
            n["users"].append(label)

    def attach(self, node_id: str, *, model: str | None = None, tools: list[str] | None = None,
               memory: bool = False, parser: bool = False) -> None:
        if model:
            self._use("model", model, node_id, f"Claude {model_label(model)}",
                      {"model": model_label(model), "note": "Set per agent in agent.yaml (model:) or subagent frontmatter; "
                                                                  "versions in config/settings.yaml."})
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
        rows: dict[int, float] = {0: -1e9, 1: -1e9, 2: -1e9}
        for desired, _, slot in sorted(items, key=lambda t: t[0]):
            row = {"tool": 1, "knowledge": 2}.get(slot["kind"], 0)
            x = max(desired, rows[row] + (120 if row else 150))
            rows[row] = x
            w, h = SIZES[slot["kind"]]
            y = bottom + (130, 270, 400)[row]
            self._n += 1
            aid = f"n{self._n}"
            info = dict(slot["info"])
            info["used_by"] = [nodes[u]["label"] for u in slot["users"]]
            if isinstance(info.get("notes"), dict):  # knowledge: one line per note, readers named
                info["notes"] = [{**x, "users": ", ".join(dict.fromkeys(x["users"]))} for x in info["notes"].values()]
                info["description"] = f"{len(info['notes'])} vault note{'s' if len(info['notes']) != 1 else ''} in this family."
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
    return {"type": "Bot", "bot": bot.id, "description": bot.role, "model": model_label(bot.model),
            "file": str(bot.path.relative_to(ROOT)), "inputs": bot.inputs,
            "subagents": [*bot.subagents, *bot.borrowed], "link": f"bot:{bot.id}", **extra}


def sub_info(bot: Bot, name: str, reg: Registry, **extra: Any) -> dict[str, Any]:
    s = bot.sub(name)
    owner = f"Subagent of {bot.name}" if s.bot == bot.id else f"Subagent of {reg.bots[s.bot].name}, used by {bot.name}"
    return {"type": owner, "description": s.description, "model": model_label(s.model),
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
                  description="Called by its bot, a workflow, or directly by you.")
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
                s = bot.sub(r)
                c.attach(nid, model=s.model, tools=s.tools, parser="```json" in s.prompt)
                c.knowledge(nid, s)
                ids.append(nid)
            m = c.node("merge", "Merge", col + 1, center, type="Merge",
                       description=f"Waits for all of: {', '.join(refs)}", step=name)
            for nid in ids:
                c.edge(nid, m)
            return ids, m, 2
        run = step.get("run")
        if run == SELF:
            nid = c.node("agent", f"Lead · {name}", col, center, type="Lead agent", step=name, bot=bot.id,
                         note=step.get("note"), description=bot.role, model=model_label(bot.model),
                         tools=[{"id": t, "desc": reg.tools[t].desc if t in reg.tools else "UNDECLARED"}
                                for t in bot.tools],
                         file=str(bot.prompt_path.relative_to(ROOT)),
                         prompt=excerpt(bot.prompt_path.read_text(encoding="utf-8"))
                         if bot.prompt_path.exists() else None)
            if not lead_done:
                c.attach(nid, model=bot.model, tools=bot.tools, memory=bool(bot.reads_vault))
                c.knowledge(nid, bot)
                lead_done = True
            return [nid], nid, 1
        s = bot.sub(run)
        nid = c.node("sub", str(run), col, center, **(sub_info(bot, run, reg, step=name, note=step.get("note"))
                                                      if s else {"description": "UNKNOWN SUBAGENT"}))
        if s:
            c.attach(nid, model=s.model, tools=s.tools, parser="```json" in s.prompt)
            c.knowledge(nid, s)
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
    c = Canvas(reg, "overview", "Overview", "Overview · Bots",
               "Every request goes to a workflow or straight to one bot. Pick a bot or a workflow to open its canvas.",
               "agents/README.md")
    trig = c.node("trigger", "When you ask", 0, 0, icon="chat", type="Trigger",
                  description="Chat, VS Code, the UI, a schedule, or a TradingView webhook.")
    bots = list(reg.bots.values())
    for k, bot in enumerate(bots):
        row = -(len(bots) - 1) / 2 + k
        nid = c.node("bot", bot.name, 1, row, **bot_info(bot))
        c.edge(trig, nid, port=k, ports=len(bots))
    c.layout_attachments()
    return c.data


def knowledge_canvas(reg: Registry) -> dict[str, Any]:
    """The brain → bots view: every note family, the tools that compute it (Tools layer) and the bots that read it."""
    c = Canvas(reg, "knowledge", "Overview", "Knowledge · Brain → Bots",
               "Which market knowledge each bot reads, and how it may use it. Turn on Tools to see what computes it. "
               "A family's note list names every reader.", "vault/00-System/Agent Map.md")
    fams: dict[str, dict[str, Any]] = {}
    for bot in reg.bots.values():
        for agent, who in [(bot, bot.name), *((s, s.ref) for s in bot.subagents.values())]:
            for name, use, via in reg.knowledge_of(agent):
                path = reg.note_path(name)
                if path is None:
                    continue
                f = fams.setdefault(knowledge_family(path), {"notes": {}, "bots": {}, "tools": set()})
                n = f["notes"].setdefault(name, {"name": name, "file": str(path.relative_to(ROOT)), "uses": set(), "users": []})
                n["uses"].add(use)
                n["users"].append(who)
                f["bots"].setdefault(bot.id, set()).add(use)
                if via:
                    f["tools"].add(via)
    order = [name for name, _ in FAMILIES if name in fams]
    fam_ids = {}
    for k, name in enumerate(order):
        f = fams[name]
        notes = [{"name": x["name"], "file": x["file"], "use": " / ".join(sorted(x["uses"])),
                  "users": ", ".join(dict.fromkeys(x["users"]))} for x in sorted(f["notes"].values(), key=lambda x: x["name"])]
        fam_ids[name] = c.node("family", f"{name} ({len(notes)})", 0, -(len(order) - 1) / 2 + k, icon="knowledge",
                               type="Knowledge family", notes=notes, uses=KNOWLEDGE_USES,
                               description=f"{len(notes)} vault notes, read by {len(f['bots'])} bots.")
    tools = sorted({t for f in fams.values() for t in f["tools"]})
    tool_ids = {}
    for k, t in enumerate(tools):
        tool = reg.tools[t]
        nid = c.node("tool", t, 1.6, (-(len(tools) - 1) / 2 + k) * 0.62, type="Tool", description=tool.desc,
                     impl=tool.impl, status=tool.status, file="config/tools.yaml")
        c.data["nodes"][-1]["layer"] = "tool"
        tool_ids[t] = nid
    bots = list(reg.bots.values())
    bot_ids = {b.id: c.node("bot", b.name, 3.2, -(len(bots) - 1) / 2 + k, **bot_info(b)) for k, b in enumerate(bots)}
    for name in order:
        for bid, uses in fams[name]["bots"].items():
            c.edge(fam_ids[name], bot_ids[bid], label=" / ".join(sorted(uses)))
        for t in fams[name]["tools"]:
            c.edge(fam_ids[name], tool_ids[t], layer="tool")
    for t, nid in tool_ids.items():
        for b in bots:
            if t in b.tools or any(t in s.tools for s in b.subagents.values()):
                c.edge(nid, bot_ids[b.id], layer="tool")
    return c.data


def build_payload(abs_root: str = str(ROOT)) -> dict[str, Any]:
    """Everything the canvas shows. Also served by GET /api/agent-map, so the two cannot drift."""
    reg = Registry.load(ROOT)
    canvases = [overview_canvas(reg), knowledge_canvas(reg)]
    canvases += [bot_canvas(reg, b) for b in reg.bots.values()]
    canvases += [workflow_canvas(reg, w) for w in reg.workflows.values()]
    avatars = {}
    for b in reg.bots.values():  # pixel-art sprites from ui/assets/bots/<id>.png, once they exist
        p = ROOT / b.avatar
        if b.avatar and p.is_file() and p.suffix.lower() in {".png", ".gif", ".webp"}:
            mime = "image/" + p.suffix.lower().lstrip(".")
            avatars[b.id] = f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()
    return {"generated_at": datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"),
            "root": abs_root, "canvases": canvases, "avatars": avatars}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--abs-root", default=str(ROOT), help="absolute project path for vscode:// links")
    args = ap.parse_args()
    payload = build_payload(args.abs_root)
    canvases = payload["canvases"]
    blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*__DATA__*/{}", blob)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} · {len(canvases)} canvases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
