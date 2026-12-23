"""Load and validate the agent framework: bots, subagents, workflows and tools.

Single source of truth used by the runtime and by ``scripts/agent_map.py``.

    agents/<bot>/agent.yaml           bot definition
    agents/<bot>/prompt.md            bot system prompt
    agents/<bot>/subagents/<name>.md  subagent (YAML frontmatter + prompt)
    workflows/<id>.yaml               cross-bot pipelines
    config/tools.yaml                 tool registry
    vault/**/*.md                     market knowledge, linked to agents by `knowledge:` (see KNOWLEDGE_USES)
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
_FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)
SELF = "self"

# How an agent may use a vault note listed under `knowledge:` (agent.yaml, subagent frontmatter). The use travels into
# the bot's prompt, so a note marked `context` is never read as a reason to enter (Market Theories, D-067).
KNOWLEDGE_USES = {
    "method": "how to compute or read it (definitions, detection rules, house rules)",
    "context": "describe it in the answer; it is NOT a reason to enter or exit: no measured edge (see Market Theories)",
    "sizing": "stop width, position size and risk; not direction",
    "evidence": "what has and has not been measured; check it before trusting any signal",
    "source": "where the data comes from, its quirks and limits",
}
SKIP_VAULT = {".obsidian", ".trash", "_templates", "assets"}
# Notes that count as market knowledge, so `make check` warns when no agent reads one. Studies in 40-Backtests join by
# name ("study", "day-by-day") or with `knowledge: true` in their frontmatter; per-strategy backtest reports do not.
KNOWLEDGE_GLOBS = ("10-Strategies/Concepts/*.md", "10-Strategies/*.md", "20-Markets/*.md", "80-Data-Sources/*.md")
STUDY = re.compile(r"\bstudy\b|day-by-day", re.IGNORECASE)

# Families group the notes on the Agent Map and Canvas, from the note's folder and frontmatter tags (first match wins).
FAMILIES = (
    ("Evidence", ()), ("Data sources", ()), ("Markets", ()), ("House rules", ()),
    ("Quant math", ("math",)), ("Macro", ("macro",)), ("Options · Volatility", ("options", "volatility", "vix", "sentiment")),
    ("Asset pricing · Fundamentals", ("asset-pricing", "fundamentals", "factors", "anomaly", "momentum", "earnings")),
    ("Crypto derivatives", ("derivatives",)), ("ICT · SMC", ("ict", "smc")),
    ("Orderflow · Auction", ("orderflow", "amt", "volume-profile", "volume", "cost-basis")),
    ("Indicators", ("indicators", "mean-reversion")),
    ("Classical TA", ("classical", "fibonacci", "harmonic", "pattern", "candlestick", "chart", "elliott", "trend", "levels")),
    ("Other frameworks", ()),
)
MOC_FAMILY = {"ICT": "ICT · SMC", "SMC": "ICT · SMC", "Orderflow": "Orderflow · Auction", "Indicators": "Indicators",
              "Other Frameworks": "Classical TA", "Quant": "Quant math", "Market Theories": "Evidence"}


def knowledge_family(path: Path) -> str:
    """The family a vault note belongs to on the maps (see FAMILIES)."""
    parts = path.parts
    if "40-Backtests" in parts or "50-Journal" in parts or path.stem in ("Market Theories", "IDX Brief Picks"):
        return "Evidence"
    if "80-Data-Sources" in parts:
        return "Data sources"
    if "20-Markets" in parts:
        return "Markets"
    if "60-Portfolio" in parts:
        return "House rules"
    if path.stem in MOC_FAMILY:
        return MOC_FAMILY[path.stem]
    try:
        meta, _ = split_frontmatter(path.read_text(encoding="utf-8"))
        tags = {str(t).lower() for t in (meta.get("tags") or [])} if isinstance(meta, dict) else set()
    except (OSError, yaml.YAMLError):
        tags = set()
    return next((name for name, keys in FAMILIES if keys and tags.intersection(keys)), "Other frameworks")


def parse_knowledge(raw: Any) -> dict[str, list[str]]:
    """`knowledge:` as {use: [note, ...]}. A plain list means `method`. Unknown uses are kept for validate() to name."""
    if not raw:
        return {}
    if isinstance(raw, list):
        return {"method": [str(x) for x in raw]}
    if isinstance(raw, dict):
        return {str(k): [str(x) for x in (v or [])] for k, v in raw.items()}
    return {"?": [str(raw)]}


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    m = _FRONTMATTER.match(text)
    if not m:
        return {}, text.strip()
    return yaml.safe_load(m.group(1)) or {}, m.group(2).strip()


def step_refs(step: dict[str, Any]) -> list[str]:
    """References a step points at (bot-internal or cross-bot)."""
    if "parallel" in step:
        return [str(r) for r in step["parallel"]]
    if "run" in step:
        return [str(step["run"])]
    return []


@dataclass
class Tool:
    id: str
    desc: str = ""
    impl: str = ""
    markets: list[str] = field(default_factory=list)
    status: str = "planned"
    notes: dict[str, list[str]] = field(default_factory=dict)  # {use: [vault notes]} explaining what it computes


@dataclass
class Subagent:
    bot: str
    name: str
    description: str
    model: str
    tools: list[str]
    prompt: str
    path: Path
    knowledge: dict[str, list[str]] = field(default_factory=dict)

    @property
    def ref(self) -> str:
        return f"{self.bot}.{self.name}"


@dataclass
class Bot:
    id: str
    name: str
    role: str
    model: str
    enabled: bool
    tools: list[str]
    declared_subagents: list[str]
    subagents: dict[str, Subagent]
    workflow: list[dict[str, Any]]
    delegates_to: list[str]
    routes: list[dict[str, Any]]
    inputs: dict[str, Any]
    reads_vault: list[str]
    outputs: list[Any]
    prompt_path: Path
    path: Path
    avatar: str = ""
    knowledge: dict[str, list[str]] = field(default_factory=dict)
    # another bot's subagent this bot uses, listed as `bot.subagent` in its `subagents:` (one definition, two users)
    borrowed: dict[str, Subagent] = field(default_factory=dict)

    def sub(self, name: str) -> Subagent | None:
        """An own subagent by name, or a borrowed one by `bot.subagent`."""
        return self.subagents.get(name) or self.borrowed.get(name)


@dataclass
class Workflow:
    id: str
    name: str
    description: str
    trigger: str
    schedule: str | None
    inputs: dict[str, Any]
    steps: list[dict[str, Any]]
    output: Any
    path: Path


@dataclass
class Issue:
    level: str  # error | warning | info
    where: str
    message: str

    def __str__(self) -> str:
        return f"[{self.level.upper()}] {self.where}: {self.message}"


@dataclass
class Registry:
    root: Path
    bots: dict[str, Bot]
    workflows: dict[str, Workflow]
    tools: dict[str, Tool]
    default_model: str = "sonnet"

    # ── loading ──────────────────────────────────────────────
    @classmethod
    def load(cls, root: Path = ROOT) -> Registry:
        settings = _load_yaml(root / "config" / "settings.yaml")
        default_model = settings.get("agents", {}).get("default_model", "sonnet")

        tools: dict[str, Tool] = {}
        for tid, spec in _load_yaml(root / "config" / "tools.yaml").items():
            spec = spec or {}
            tools[tid] = Tool(
                id=tid,
                desc=spec.get("desc", ""),
                impl=spec.get("impl", ""),
                markets=list(spec.get("markets", [])),
                status=spec.get("status", "planned"),
                notes=parse_knowledge(spec.get("notes")),
            )

        bots: dict[str, Bot] = {}
        for agent_file in sorted((root / "agents").glob("*/agent.yaml")):
            bot_dir = agent_file.parent
            if bot_dir.name.startswith("_"):
                continue
            spec = _load_yaml(agent_file)
            bot_id = spec.get("id", bot_dir.name)
            model = spec.get("model", default_model)
            subs: dict[str, Subagent] = {}
            for md in sorted((bot_dir / "subagents").glob("*.md")):
                meta, body = split_frontmatter(md.read_text(encoding="utf-8"))
                name = meta.get("name", md.stem)
                subs[name] = Subagent(
                    bot=bot_id,
                    name=name,
                    description=meta.get("description", ""),
                    model=meta.get("model", model),
                    tools=list(meta.get("tools", []) or []),
                    prompt=body,
                    path=md,
                    knowledge=parse_knowledge(meta.get("knowledge")),
                )
            bots[bot_id] = Bot(
                id=bot_id,
                name=spec.get("name", bot_id),
                role=" ".join(str(spec.get("role", "")).split()),
                model=model,
                enabled=bool(spec.get("enabled", True)),
                tools=list(spec.get("tools", []) or []),
                declared_subagents=list(spec.get("subagents", []) or []),
                subagents=subs,
                workflow=list(spec.get("workflow", []) or []),
                delegates_to=list(spec.get("delegates_to", []) or []),
                routes=list(spec.get("routes", []) or []),
                inputs=dict(spec.get("inputs", {}) or {}),
                reads_vault=list(spec.get("reads_vault", []) or []),
                outputs=list(spec.get("outputs", []) or []),
                prompt_path=bot_dir / spec.get("prompt", "prompt.md"),
                path=agent_file,
                avatar=spec.get("avatar", f"ui/assets/bots/{bot_id}.png"),
                knowledge=parse_knowledge(spec.get("knowledge")),
            )

        workflows: dict[str, Workflow] = {}
        for wf_file in sorted((root / "workflows").glob("*.yaml")):
            spec = _load_yaml(wf_file)
            wid = spec.get("id", wf_file.stem)
            workflows[wid] = Workflow(
                id=wid,
                name=spec.get("name", wid),
                description=spec.get("description", ""),
                trigger=spec.get("trigger", "manual"),
                schedule=spec.get("schedule"),
                inputs=dict(spec.get("inputs", {}) or {}),
                steps=list(spec.get("steps", []) or []),
                output=spec.get("output"),
                path=wf_file,
            )

        for bot in bots.values():  # borrowed subagents resolve to their owner's definition
            for name in bot.declared_subagents:
                owner, dot, sub_name = name.partition(".")
                if dot and owner in bots and sub_name in bots[owner].subagents:
                    bot.borrowed[name] = bots[owner].subagents[sub_name]

        return cls(root=root, bots=bots, workflows=workflows, tools=tools,
                   default_model=default_model)

    # ── lookup ───────────────────────────────────────────────
    def resolve(self, ref: str) -> Bot | Subagent | None:
        """Resolve ``bot`` or ``bot.subagent``."""
        if "." in ref:
            bot_id, sub = ref.split(".", 1)
            bot = self.bots.get(bot_id)
            return bot.subagents.get(sub) if bot else None
        return self.bots.get(ref)

    # ── knowledge ────────────────────────────────────────────
    def notes(self) -> dict[str, Path]:
        """Every vault note by lower-case name (the [[wikilink]] text). Read once per registry."""
        cached = getattr(self, "_notes", None)
        if cached is None:
            vault = self.root / "vault"
            cached = {}
            for p in sorted(vault.rglob("*.md")) if vault.is_dir() else []:
                if not SKIP_VAULT.intersection(p.relative_to(vault).parts):
                    cached.setdefault(p.stem.lower(), p)
            self._notes = cached
        return cached

    def note_path(self, name: str) -> Path | None:
        return self.notes().get(name.strip().removesuffix(".md").lower())

    def knowledge_of(self, agent: Bot | Subagent) -> list[tuple[str, str, str]]:
        """(note, use, via) for one bot or subagent: what it declares (via "") plus the notes that explain the tools it
        may call (via the tool id, with the use the tool gives it), so a bot handed quant.vix also gets [[VIX]] as
        context. A note the agent declares itself keeps the agent's use."""
        out: dict[str, tuple[str, str, str]] = {}
        for use, names in agent.knowledge.items():
            for n in names:
                out.setdefault(n.lower(), (n, use, ""))
        for t in agent.tools:
            for use, names in (self.tools[t].notes if t in self.tools else {}).items():
                for n in names:
                    out.setdefault(n.lower(), (n, use, t))
        return list(out.values())

    def market_knowledge(self) -> list[Path]:
        """The notes that should each be read by at least one agent (see KNOWLEDGE_GLOBS)."""
        vault = self.root / "vault"
        found = {p for g in KNOWLEDGE_GLOBS for p in vault.glob(g)}
        for p in (vault / "40-Backtests").glob("*.md"):
            if STUDY.search(p.stem) or re.search(r"^knowledge:\s*true\s*$", p.read_text(encoding="utf-8")[:600], re.MULTILINE):
                found.add(p)
        return sorted(found)

    def knowledge_users(self) -> dict[str, list[tuple[str, str, str]]]:
        """Lower-case note name -> [(agent ref, use, via)] across every bot and subagent, and the tools that cite it."""
        users: dict[str, list[tuple[str, str, str]]] = {}
        for bot in self.bots.values():
            for agent, ref in [(bot, bot.id), *((s, s.ref) for s in bot.subagents.values())]:
                for n, use, via in self.knowledge_of(agent):
                    users.setdefault(n.lower(), []).append((ref, use, via))
        return users

    def tool_usage(self) -> dict[str, list[str]]:
        usage: dict[str, list[str]] = {tid: [] for tid in self.tools}
        for bot in self.bots.values():
            for t in bot.tools:
                usage.setdefault(t, []).append(bot.id)
            for sub in bot.subagents.values():
                for t in sub.tools:
                    usage.setdefault(t, []).append(sub.ref)
        return usage

    # ── validation ───────────────────────────────────────────
    def validate(self) -> list[Issue]:
        issues: list[Issue] = []
        rel = lambda p: str(p.relative_to(self.root))

        for bot in self.bots.values():
            where = rel(bot.path)
            if not bot.prompt_path.exists():
                issues.append(Issue("error", where, f"prompt file missing: {rel(bot.prompt_path)}"))
            for t in bot.tools:
                if t not in self.tools:
                    issues.append(Issue("error", where, f"unknown tool '{t}'"))
            for name in bot.declared_subagents:
                if bot.sub(name) is None:
                    issues.append(Issue("error", where, f"borrowed subagent '{name}' not found (write it as bot.subagent)"
                                        if "." in name else f"subagent '{name}' listed but no subagents/{name}.md"))
            for name, sub in bot.subagents.items():
                if name not in bot.declared_subagents:
                    issues.append(Issue("warning", rel(sub.path), "file exists but not listed in agent.yaml subagents"))
                if sub.path.stem != name:
                    issues.append(Issue("warning", rel(sub.path), f"frontmatter name '{name}' != filename"))
                if not sub.description:
                    issues.append(Issue("warning", rel(sub.path), "missing description"))
                for t in sub.tools:
                    if t not in self.tools:
                        issues.append(Issue("error", rel(sub.path), f"unknown tool '{t}'"))
            for d in bot.delegates_to:
                if d not in self.bots:
                    issues.append(Issue("error", where, f"delegates_to unknown bot '{d}'"))
            for r in bot.routes:
                target = str(r.get("to", ""))
                kind, _, tid = target.partition(":")
                ok = (target == "vault"
                      or (kind == "workflow" and tid in self.workflows)
                      or (kind == "bot" and tid in self.bots))
                if not ok:
                    issues.append(Issue("error", where, f"route '{r.get('intent')}' -> unknown target '{target}'"))
            for i, step in enumerate(bot.workflow):
                label = step.get("step", f"#{i}")
                refs = step_refs(step)
                if not refs:
                    issues.append(Issue("error", where, f"workflow step '{label}' needs run: or parallel:"))
                for r in refs:
                    if r != SELF and r not in bot.declared_subagents:
                        issues.append(Issue("error", where, f"workflow step '{label}' references unknown subagent '{r}'"))
            used = {r for s in bot.workflow for r in step_refs(s)}
            for name in bot.declared_subagents:
                if name not in used:
                    issues.append(Issue("warning", where, f"subagent '{name}' never used in workflow"))

        for wf in self.workflows.values():
            where = rel(wf.path)
            ids = [s.get("id") for s in wf.steps]
            if len(ids) != len(set(ids)):
                issues.append(Issue("error", where, "duplicate step ids"))
            for s in wf.steps:
                sid = s.get("id", "?")
                if "gate" in s:
                    if s.get("on_fail") and s["on_fail"] not in ids:
                        issues.append(Issue("error", where, f"gate '{sid}' on_fail -> unknown step '{s['on_fail']}'"))
                    continue
                refs = step_refs(s)
                if not refs:
                    issues.append(Issue("error", where, f"step '{sid}' needs run:, parallel: or gate:"))
                for r in refs:
                    if self.resolve(r) is None:
                        issues.append(Issue("error", where, f"step '{sid}' references unknown '{r}'"))
                for n in s.get("needs", []) or []:
                    if n not in ids:
                        issues.append(Issue("error", where, f"step '{sid}' needs unknown step '{n}'"))

        # knowledge: every listed note exists, every use is known, and no market knowledge sits unread
        agents = [(bot, rel(bot.path)) for bot in self.bots.values()]
        agents += [(s, rel(s.path)) for bot in self.bots.values() for s in bot.subagents.values()]
        for agent, where in agents:
            for use, names in agent.knowledge.items():
                if use not in KNOWLEDGE_USES:
                    issues.append(Issue("error", where, f"knowledge use '{use}' unknown (use one of: {', '.join(KNOWLEDGE_USES)})"))
                for n in names:
                    if self.note_path(n) is None:
                        issues.append(Issue("error", where, f"knowledge note [[{n}]] not found in vault/"))
        for t in self.tools.values():
            for use, names in t.notes.items():
                if use not in KNOWLEDGE_USES:
                    issues.append(Issue("error", "config/tools.yaml", f"tool '{t.id}' notes use '{use}' unknown"))
                for n in names:
                    if self.note_path(n) is None:
                        issues.append(Issue("error", "config/tools.yaml", f"tool '{t.id}' notes: [[{n}]] not found in vault/"))
        users = self.knowledge_users()
        for p in self.market_knowledge():
            if p.stem.lower() not in users:
                issues.append(Issue("warning", rel(p), "market knowledge no agent reads: add it to a bot's or subagent's "
                                                       "`knowledge:` (or to a tool's `notes:`), then make map"))

        for tid, users_ in self.tool_usage().items():
            if tid in self.tools and not users_:
                issues.append(Issue("info", "config/tools.yaml", f"tool '{tid}' not used by any agent"))
        return issues
