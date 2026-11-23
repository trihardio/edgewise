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
import tempfile
import threading
from collections.abc import Iterable, Iterator
from datetime import UTC, datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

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
    lines.append("Working commands today: `python -m edgewise validate|backtest|new-strategy …` (see docs/strategy-dsl.md); "
                 "`python -m edgewise news us|idx|crypto` or `news SYMBOL --hours 72` (headlines, JSON); "
                 "`python -m edgewise fundamentals SYMBOL` (statements, ratios, valuation, next earnings, JSON).")
    return "\n".join(lines)


def agents_json(reg: Registry, bot: Bot, model: str | None = None, borrowed: bool = True) -> dict[str, dict[str, Any]]:
    """`model` overrides every subagent's model for one run (cost control); None keeps agent definitions.
    Borrowed subagents (another bot's, listed as `bot.subagent`) keep their owner's name, e.g. research-fundamentals."""
    out = {}
    for sub in [*bot.subagents.values(), *(bot.borrowed.values() if borrowed else [])]:
        out[_claude_name(sub.bot, sub.name)] = {
            "description": sub.description,
            "prompt": _header(bot, sub, reg) + "\n\n" + sub.prompt,
            "tools": WRITE_SET if WRITE_TOOLS & set(sub.tools) else READ_SET,
            "model": model or sub.model,
        }
    return out


DESK_REPORT = ROOT / "agents" / "_desk" / "report.md"  # the answer format the Desk's report window draws


def system_prompt(reg: Registry, bot: Bot, report: bool = False) -> str:
    """`report`: append the Desk's answer format (Markdown plus an `edgewise` JSON block for the charts)."""
    wf = yaml.safe_dump(bot.workflow, sort_keys=False, allow_unicode=True)
    names = {s: _claude_name(*s.split(".", 1)) if "." in s else _claude_name(bot.id, s) for s in bot.declared_subagents}
    parts = [
        _header(bot, None, reg),
        bot.prompt_path.read_text(encoding="utf-8"),
        "## Your workflow (agents/" + bot.id + "/agent.yaml)\nRun these steps in order. `parallel` steps: "
        "delegate to those subagents at the same time. `run: self` means you do it.\n```yaml\n" + wf + "```",
        "Subagent names to delegate to: " + ", ".join(f"{k} → {v}" for k, v in names.items()),
    ]
    if report:
        parts.append(DESK_REPORT.read_text(encoding="utf-8"))
    return "\n\n".join(parts)


def _command(reg: Registry, bot: Bot, task: str, model: str | None, report: bool, stream: bool = False) -> tuple[list[str], dict[str, str], dict[str, Any]]:
    """The `claude -p` command for one bot run, the environment to run it in, and the agent settings.
    `stream` asks for one JSON event per line (needs --verbose), which the Desk's live view reads."""
    cfg = settings()
    fmt = ["--output-format", "stream-json", "--verbose"] if stream else ["--output-format", "json"]
    cmd = ["claude", "-p", task, *fmt, "--model", model or bot.model,
           "--append-system-prompt", system_prompt(reg, bot, report),
           "--agents", json.dumps(agents_json(reg, bot, model)),
           "--permission-mode", cfg.get("permission_mode", "acceptEdits"),
           "--allowedTools", ",".join(ALLOWED)]
    env = os.environ.copy()
    if cfg.get("backend", "claude-subscription") == "claude-subscription":
        for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
            env.pop(k, None)
    return cmd, env, cfg


def run_bot(bot_id: str, task: str, *, dry_run: bool = False, timeout: int = 1800,
            model: str | None = None, report: bool = False) -> dict[str, Any]:
    """`model` (sonnet | opus | haiku) overrides the bot's and its subagents' models for this run only.
    `report` asks for the Desk's answer format (see system_prompt)."""
    if model is not None and model not in ("sonnet", "opus", "haiku"):
        raise ValueError(f"model must be sonnet, opus or haiku, not '{model}'")
    reg = Registry.load(ROOT)
    bot = reg.bots.get(bot_id)
    if bot is None:
        raise ValueError(f"unknown bot '{bot_id}'. Options: {', '.join(reg.bots)}")
    cmd, env, cfg = _command(reg, bot, task, model, report)
    if dry_run:
        shown = [c if len(c) < 120 else c[:117] + "…" for c in cmd]
        return {"ok": True, "backend": cfg.get("backend"), "cmd": shown,
                "subagents": list(agents_json(reg, bot, model)), "model": model or bot.model}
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


# ── live view: what a running bot is doing, for the Desk ─────────────────────

def _short(text: Any, n: int = 90) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1] + "…"


def describe_tool(name: str, inp: dict[str, Any]) -> dict[str, Any]:
    """A tool call as the Desk shows it: an activity kind (it picks the animation), a plain label, a short detail and,
    for a teammate, the teammate's name."""
    def rel(p: Any) -> str:
        return str(p).replace(str(ROOT) + "/", "")

    if name == "WebSearch":
        return {"kind": "search", "label": "Searching the web", "detail": _short(inp.get("query", ""))}
    if name == "WebFetch":
        url = str(inp.get("url", ""))
        return {"kind": "crawl", "label": "Reading a web page", "detail": _short(urlparse(url).netloc or url)}
    if name == "Read":
        return {"kind": "read", "label": "Reading a note", "detail": _short(rel(inp.get("file_path", "")))}
    if name in ("Grep", "Glob"):
        return {"kind": "scan", "label": "Searching the vault" if name == "Grep" else "Looking for files", "detail": _short(inp.get("pattern", ""))}
    if name in ("Write", "Edit", "NotebookEdit"):
        return {"kind": "write", "label": "Writing a note", "detail": _short(rel(inp.get("file_path", "")))}
    if name in ("Agent", "Task"):
        who = str(inp.get("subagent_type") or inp.get("description") or "a teammate")
        return {"kind": "delegate", "label": "Asking a teammate", "detail": _short(who), "child": who}
    if name == "TodoWrite":
        return {"kind": "plan", "label": "Planning the work", "detail": ""}
    if name == "Bash":
        cmd = str(inp.get("command", ""))
        if " edgewise news" in cmd:
            return {"kind": "crawl", "label": "Collecting headlines", "detail": _short(cmd)}
        if " edgewise fundamentals" in cmd:
            return {"kind": "crawl", "label": "Pulling company data", "detail": _short(cmd)}
        if " edgewise backtest" in cmd:
            return {"kind": "compute", "label": "Running a backtest", "detail": _short(cmd)}
        return {"kind": "compute", "label": "Running a command", "detail": _short(inp.get("description") or cmd)}
    return {"kind": "tool", "label": "Using " + name.replace("mcp__", "").replace("__", " · "), "detail": ""}


def normalize_stream(lines: Iterable[str]) -> Iterator[dict[str, Any]]:
    """Claude Code's `--output-format stream-json` lines to the Desk's events: step (a tool call starts), step_done, think,
    say (the bot is writing; only the length, never the text) and, last, result. Events from a teammate carry its name
    in `sub`. Lines that are not JSON, and event types we do not use (hooks, init, rate limits), are skipped."""
    teammates: dict[str, str] = {}  # id of an Agent call -> the teammate it started
    for line in lines:
        try:
            ev = json.loads(line)
        except (json.JSONDecodeError, TypeError):
            continue
        if not isinstance(ev, dict):
            continue
        kind = ev.get("type")
        sub = teammates.get(ev.get("parent_tool_use_id") or "")
        content = (ev.get("message") or {}).get("content")
        blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
        if kind == "assistant":
            for b in blocks:
                if b.get("type") == "tool_use":
                    info = describe_tool(str(b.get("name", "")), b.get("input") or {})
                    if info.get("child"):
                        teammates[str(b.get("id"))] = info["child"]
                    yield {"type": "step", "id": b.get("id"), "tool": b.get("name"), "sub": sub,
                           **{k: v for k, v in info.items() if k != "child"}}
                elif b.get("type") == "thinking":
                    yield {"type": "think", "sub": sub}
                elif b.get("type") == "text" and str(b.get("text", "")).strip():
                    yield {"type": "say", "chars": len(str(b["text"])), "sub": sub}
        elif kind == "user":
            for b in blocks:
                if b.get("type") == "tool_result":
                    yield {"type": "step_done", "id": b.get("tool_use_id"), "ok": not b.get("is_error")}
        elif kind == "result":
            yield {"type": "result", "ok": ev.get("subtype") == "success" and not ev.get("is_error"),
                   "result": str(ev.get("result", "")), "duration_s": round((ev.get("duration_ms") or 0) / 1000, 1),
                   "cost_usd": ev.get("total_cost_usd"), "raw": ev}


def stream_bot(bot_id: str, task: str, *, model: str | None = None, report: bool = False, timeout: int = 1800) -> Iterator[dict[str, Any]]:
    """Run a bot like run_bot, but yield what it does as it goes (see normalize_stream). Always ends with a `result` or an
    `error` event. Closing the generator stops the Claude process."""
    reg = Registry.load(ROOT)
    bot = reg.bots.get(bot_id)
    if bot is None:
        raise ValueError(f"unknown bot '{bot_id}'. Options: {', '.join(reg.bots)}")
    if not shutil.which("claude"):
        yield {"type": "error", "status": 502, "message": "Claude Code CLI not found. Install Claude Code, run `claude` once and /login with your Claude subscription."}
        return
    cmd, env, cfg = _command(reg, bot, task, model, report, stream=True)
    started = datetime.now(UTC)
    yield {"type": "start", "bot": bot_id, "model": model or bot.model, "team": list(bot.subagents)}
    with tempfile.TemporaryFile("w+") as err:  # the CLI's own messages, read only if the run fails
        proc = subprocess.Popen(cmd, env=env, cwd=ROOT, stdout=subprocess.PIPE, stderr=err, text=True, bufsize=1)
        timed_out = threading.Event()
        timer = threading.Timer(timeout, lambda: (timed_out.set(), proc.kill()))
        timer.start()
        final: dict[str, Any] | None = None
        try:
            for ev in normalize_stream(proc.stdout):  # type: ignore[arg-type]
                if ev["type"] == "result":
                    final = ev
                else:
                    yield ev
            proc.wait()
        finally:
            timer.cancel()
            if proc.poll() is None:
                proc.kill()
        if timed_out.is_set():
            yield {"type": "error", "status": 504, "message": "The bot run timed out. Try a narrower task."}
            return
        if final is None:
            err.seek(0)
            yield {"type": "error", "status": 502, "message": "The bot run failed: " + (err.read().strip()[-300:] or "the Claude CLI exited without an answer")}
            return
        if cfg.get("log_runs", True):
            log = ROOT / settings_path("run_logs") / f"{started:%Y%m%d-%H%M%S}-{bot_id}.json"
            log.parent.mkdir(parents=True, exist_ok=True)
            log.write_text(json.dumps({"bot": bot_id, "task": task, "started": started.isoformat(),
                                       "returncode": proc.returncode, "output": final["raw"]}, indent=2, default=str))
        yield {k: v for k, v in final.items() if k != "raw"}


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
        for name, spec in agents_json(reg, bot, borrowed=False).items():  # a borrowed one is its owner's file
            front = {"name": name, "description": f"[Edgewise · {bot.name}] {spec['description']}",
                     "tools": ", ".join(spec["tools"]), "model": spec["model"]}
            body = ("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=1000) +
                    "---\n<!-- GENERATED by `make sync-claude` from agents/" + bot.id +
                    ". Edit the source file, not this one. -->\n\n" + spec["prompt"] + "\n")
            path = dst / f"{name}.md"
            path.write_text(body, encoding="utf-8")
            written.append(str(path.relative_to(ROOT)))
    return written
