"""Run Edgewise bots on YOUR Claude subscription via the local Claude Code CLI.

How it works
- Each bot runs as one headless Claude Code session: `claude -p "<task>"` with
  · the bot's prompt.md + its workflow appended to the system prompt
  · its subagents passed with `--agents` (Claude Code spawns them itself)
  · the bot's model (`--model sonnet|opus|haiku`), JSON output, scoped tool permissions
- Auth: Claude Code uses your claude.ai (Pro/Max) login unless an API key env var is present.
  In `-p` mode an ANTHROPIC_API_KEY always wins, so with backend `claude-subscription` we strip
  it from the child environment. Don't pass `--bare` (bare mode never reads the subscription login).
- Personal use only (Decision D-008). Runs count toward your plan's usage limits.

Docs: https://code.claude.com/docs/en/headless · https://code.claude.com/docs/en/authentication
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from edgewise.core.registry import Bot, Registry, Subagent

ROOT = Path(__file__).resolve().parents[3]
WRITE_TOOLS = {"vault.write", "code.write"}
READ_SET = ["Read", "Glob", "Grep", "Bash", "WebSearch", "WebFetch"]
WRITE_SET = READ_SET + ["Write", "Edit"]
ALLOWED = ["Read", "Glob", "Grep", "WebSearch", "WebFetch", "Write", "Edit",
           "Bash(python -m edgewise *)", "Bash(.venv/bin/python -m edgewise *)", "Bash(make *)"]


def settings() -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8")).get("agents", {})


def _claude_name(bot: str, sub: str) -> str:
    return f"{bot}-{sub}"


def _header(bot: Bot, sub: Subagent | None, reg: Registry) -> str:
    tools = sub.tools if sub else bot.tools
    lines = [f"You are part of Edgewise (personal trading terminal), bot: {bot.name}.",
             "Project rules: read CLAUDE.md. Knowledge: vault/ (Obsidian). Never place real orders.",
             "Edgewise tools you are meant to use (config/tools.yaml). If a tool is still `planned`, "
             "say which data you could not get instead of guessing:"]
    for t in tools:
        tool = reg.tools.get(t)
        lines.append(f"- {t} [{tool.status if tool else '?'}]: {tool.desc if tool else ''}")
    lines.append("Working commands today: `python -m edgewise validate|backtest|new-strategy …` (see docs/strategy-dsl.md).")
    return "\n".join(lines)


def agents_json(reg: Registry, bot: Bot) -> dict[str, dict[str, Any]]:
    out = {}
    for sub in bot.subagents.values():
        out[_claude_name(bot.id, sub.name)] = {
            "description": sub.description,
            "prompt": _header(bot, sub, reg) + "\n\n" + sub.prompt,
            "tools": WRITE_SET if WRITE_TOOLS & set(sub.tools) else READ_SET,
            "model": sub.model,
        }
    return out


def system_prompt(reg: Registry, bot: Bot) -> str:
    wf = yaml.safe_dump(bot.workflow, sort_keys=False, allow_unicode=True)
    names = {s: _claude_name(bot.id, s) for s in bot.subagents}
    return "\n\n".join([
        _header(bot, None, reg),
        bot.prompt_path.read_text(encoding="utf-8"),
        "## Your workflow (agents/" + bot.id + "/agent.yaml)\nRun these steps in order. `parallel` steps: "
        "delegate to those subagents at the same time. `run: self` means you do it.\n```yaml\n" + wf + "```",
        "Subagent names to delegate to: " + ", ".join(f"{k} → {v}" for k, v in names.items()),
    ])


def run_bot(bot_id: str, task: str, *, dry_run: bool = False, timeout: int = 1800) -> dict[str, Any]:
    reg = Registry.load(ROOT)
    bot = reg.bots.get(bot_id)
    if bot is None:
        raise ValueError(f"unknown bot '{bot_id}'. Options: {', '.join(reg.bots)}")
    cfg = settings()
    cmd = ["claude", "-p", task, "--output-format", "json", "--model", bot.model,
           "--append-system-prompt", system_prompt(reg, bot),
           "--agents", json.dumps(agents_json(reg, bot)),
           "--permission-mode", cfg.get("permission_mode", "acceptEdits"),
           "--allowedTools", ",".join(ALLOWED)]
    env = os.environ.copy()
    if cfg.get("backend", "claude-subscription") == "claude-subscription":
        for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
            env.pop(k, None)
    if dry_run:
        shown = [c if len(c) < 120 else c[:117] + "…" for c in cmd]
        return {"ok": True, "backend": cfg.get("backend"), "cmd": shown,
                "subagents": list(agents_json(reg, bot))}
    if not shutil.which("claude"):
        return {"ok": False, "error": "Claude Code CLI not found. Install Claude Code, run `claude` once "
                                      "and /login with your Claude subscription."}
    started = datetime.now(timezone.utc)
    proc = subprocess.run(cmd, env=env, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        data = {"result": proc.stdout.strip(), "stderr": proc.stderr.strip()[-2000:]}
    data["ok"] = proc.returncode == 0
    if cfg.get("log_runs", True):
        log = ROOT / settings_path("run_logs") / f"{started:%Y%m%d-%H%M%S}-{bot_id}.json"
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(json.dumps({"bot": bot_id, "task": task, "started": started.isoformat(),
                                   "returncode": proc.returncode, "output": data}, indent=2, default=str))
    return data


def settings_path(key: str) -> str:
    cfg = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
    return cfg.get("paths", {}).get(key, "logs/runs")


def sync_claude_agents() -> list[str]:
    """Export every subagent as a Claude Code project subagent so you can call them in VS Code."""
    reg = Registry.load(ROOT)
    dst = ROOT / ".claude" / "agents" / "edgewise"
    dst.mkdir(parents=True, exist_ok=True)
    written = []
    for bot in reg.bots.values():
        for name, spec in agents_json(reg, bot).items():
            front = {"name": name, "description": f"[Edgewise · {bot.name}] {spec['description']}",
                     "tools": ", ".join(spec["tools"]), "model": spec["model"]}
            body = ("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=1000) +
                    "---\n<!-- GENERATED by `make sync-claude` from agents/" + bot.id +
                    ". Edit the source file, not this one. -->\n\n" + spec["prompt"] + "\n")
            path = dst / f"{name}.md"
            path.write_text(body, encoding="utf-8")
            written.append(str(path.relative_to(ROOT)))
    return written
