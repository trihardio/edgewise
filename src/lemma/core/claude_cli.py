"""Run Lemma bots on YOUR Claude subscription via the local Claude Code CLI.

How it works
- Each bot runs as one headless Claude Code session: `claude -p "<task>"` with
  · the bot's prompt.md + its workflow appended to the system prompt
  · its subagents passed with `--agents` (Claude Code spawns them itself)
  · the bot's model (`--model`, the exact version from config/settings.yaml), JSON output, scoped tool permissions
- Auth: Claude Code uses your claude.ai (Pro/Max) login unless an API key env var is present.
  In `-p` mode an ANTHROPIC_API_KEY always wins, so with backend `claude-subscription` we strip
  it from the child environment. Don't pass `--bare` (bare mode never reads the subscription login).
- Personal use only (Decision D-008). Runs count toward your plan's usage limits.

Docs: https://code.claude.com/docs/en/headless · https://code.claude.com/docs/en/authentication
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
from collections.abc import Iterable, Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml

from lemma.core import run_log
from lemma.core.registry import KNOWLEDGE_USES, Bot, Registry, Subagent

ROOT = Path(__file__).resolve().parents[3]
WRITE_TOOLS = {"vault.write", "code.write"}
READ_SET = ["Read", "Glob", "Grep", "Bash", "WebSearch", "WebFetch"]
WRITE_SET = READ_SET + ["Write", "Edit"]
ALLOWED = ["Read", "Glob", "Grep", "WebSearch", "WebFetch", "Write", "Edit",
           "Bash(python -m lemma *)", "Bash(.venv/bin/python -m lemma *)", "Bash(make *)"]
# A bot may never start another paid run (credit drain), install software, or build the shared ui/dist (SECURITY.md).
DENIED = ["Bash(python -m lemma agent *)", "Bash(.venv/bin/python -m lemma agent *)", "Bash(make agent*)",
          "Bash(make setup*)", "Bash(make ui-setup*)", "Bash(make desktop*)", "Bash(make run-all*)", "Bash(make ui-build*)",
          "Bash(make sync-claude*)"]


def settings() -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8")).get("agents", {})


def model_id(name: str) -> str:
    """The exact model a family name (opus, sonnet, haiku) runs on: `agents.models` in config/settings.yaml."""
    return settings().get("models", {}).get(name, name)


def model_label(name: str) -> str:
    """"Sonnet 5.6" for `sonnet`, as the dashboard shows it."""
    family, *version = model_id(name).removeprefix("claude-").split("-")
    return f"{family.capitalize()} {'.'.join(version)}".strip()


def _claude_name(bot: str, sub: str) -> str:
    return f"{bot}-{sub}"


def _header(bot: Bot, sub: Subagent | None, reg: Registry) -> str:
    tools = sub.tools if sub else bot.tools
    lines = [f"You are part of Lemma (personal trading terminal), bot: {bot.name}.",
             "Project rules: read CLAUDE.md. Knowledge: vault/ (Obsidian). Never place real orders.",
             ("Lemma tools you are meant to use (config/tools.yaml). If a tool is still `planned`, "
              "say which data you could not get instead of guessing:")]
    for t in tools:
        tool = reg.tools.get(t)
        lines.append(f"- {t} [{tool.status if tool else '?'}]: {tool.desc if tool else ''}")
    lines.append("Working commands today: `.venv/bin/python -m lemma validate|backtest|new-strategy …` (see docs/strategy-dsl.md); "
                 "`.venv/bin/python -m lemma news us|idx|crypto` or `news SYMBOL --hours 72` (headlines, JSON); "
                 "`.venv/bin/python -m lemma fundamentals SYMBOL` (statements, ratios, valuation, next earnings, JSON); "
                 "`.venv/bin/python -m lemma pack SYMBOL` (the research data pack: prices, cost distribution, flows, JSON); "
                 "`.venv/bin/python -m lemma range NQ|NDX|ES|SPX|RTY|GC|CL|BTC|IHSG [--equity N --stop-pct 50 --contract MNQ]` "
                 "(next session's high-low range forecast with its out-of-sample record, and the size under config/risk.yaml; JSON); "
                 "`.venv/bin/python -m lemma avgdown SYMBOL --avg A --lots N [--cancel C --stages 20@3000 30@3200x2 --targets T …]` "
                 "(a losing long: break-even, loss at the cancel level, staged adds in lots, limit checks and the move; advice only, JSON); "
                 "`.venv/bin/python -m lemma hunt --market idx|crypto|all`, `hunt-decide RUN_ID SYMBOL take|skip --reason …`, "
                 "`hunt-learn` and `grades` (the Screener's paper hunt, its final calls, its learning loop, strategy grades; JSON).")
    lines += knowledge_lines(reg, sub or bot)
    lines.append(SPEED_RULES)
    return "\n".join(lines)


def knowledge_lines(reg: Registry, agent: Bot | Subagent) -> list[str]:
    """The vault notes for this agent's role (its `knowledge:` plus its tools' `notes:`), grouped by how it may use them.
    Names only: a note is read when the task touches it, so the prompt stays short."""
    groups: dict[str, list[str]] = {}
    for name, use, _ in reg.knowledge_of(agent):
        groups.setdefault(use, []).append(name)
    if not groups:
        return []
    out = [("Knowledge for your role (vault notes; open one with Glob `vault/**/<name>.md` when the task touches it, "
            "not all of them). How you may use each group:")]
    out += [f"- {use}, {KNOWLEDGE_USES.get(use, '')}: {', '.join(names)}" for use, names in groups.items()]
    return out


# Rassam waits on the Desk while a bot works. The slow runs went to web scraping (one RAJA run made 112 page fetches)
# and to shell commands that are refused anyway.
SPEED_RULES = """Speed rules (someone is watching this run live):
- Data first: if a data pack file is named, read it before anything else and treat its numbers as the source. Then the
  `.venv/bin/python -m lemma …` commands above. Use the web only for what those lack.
- Web budget for your whole job: at most 6 searches and 8 page fetches. Skip PDFs. Stop once you have what was asked.
- Shell: use `python -m lemma …` and `make …`. Other commands may be refused, and exploring the repo (ls, find, cat,
  python -c) wastes the run: use Read, Glob and Grep, and only for files your instructions name.
- Answer with the facts, numbers and sources that were asked for, no preamble."""


def agents_json(reg: Registry, bot: Bot, model: str | None = None, borrowed: bool = True, note: str = "") -> dict[str, dict[str, Any]]:
    """`model` overrides every subagent's model for one run (cost control); None keeps agent definitions.
    Borrowed subagents (another bot's, listed as `bot.subagent`) keep their owner's name, e.g. research-fundamentals.
    `note` is added to every subagent's prompt for this run (the data pack's path)."""
    out = {}
    for sub in [*bot.subagents.values(), *(bot.borrowed.values() if borrowed else [])]:
        out[_claude_name(sub.bot, sub.name)] = {
            "description": sub.description,
            "prompt": _header(bot, sub, reg) + "\n\n" + sub.prompt + (f"\n\n{note}" if note else ""),
            "tools": WRITE_SET if WRITE_TOOLS & set(sub.tools) else READ_SET,
            "model": model_id(model or sub.model),
        }
    return out


DESK_REPORT = ROOT / "agents" / "_desk" / "report.md"  # the answer format the Desk's report window draws


def system_prompt(reg: Registry, bot: Bot, report: bool = False) -> str:
    """`report`: append the Desk's answer format (Markdown plus a `lemma` JSON block for the charts)."""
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


def _clean_env(cfg: dict[str, Any]) -> dict[str, str]:
    """The environment a bot runs in: ours, minus anything that ties it to another Claude Code session.
    Why (2026-11-24): the API was started from a VS Code Claude tab, so every bot inherited CLAUDE_CODE_CHILD_SESSION,
    CLAUDE_CODE_SESSION_ATTENDED and that tab's messaging socket. It then sent its permission prompts to that tab and
    waited on them forever ("Running a command" for 17+ minutes). Auth variables are kept."""
    keep = {"CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY"}
    drop = {"CLAUDECODE", "CLAUDE_PID", "CLAUDE_EFFORT", "CLAUDE_AGENT_SDK_VERSION", "AI_AGENT", "MCP_CONNECTION_NONBLOCKING"}
    env = {k: v for k, v in os.environ.items()
           if k in keep or not (k in drop or k.startswith(("CLAUDE_CODE_", "VSCODE_")))}
    if cfg.get("backend", "claude-subscription") == "claude-subscription":
        for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
            env.pop(k, None)
    venv = ROOT / ".venv" / ("Scripts" if os.name == "nt" else "bin")
    if venv.is_dir():  # so the prompts' `python -m lemma …` is the project's Python (the API's PATH may have no python)
        env["PATH"] = f"{venv}{os.pathsep}{env.get('PATH', '')}"
    return env


def _command(reg: Registry, bot: Bot, task: str, model: str | None, report: bool, stream: bool = False,
             note: str = "") -> tuple[list[str], dict[str, str], dict[str, Any]]:
    """The `claude -p` command for one bot run, the environment to run it in, and the agent settings.
    `stream` asks for one JSON event per line (needs --verbose), which the Desk's live view reads. `note` (the data pack's
    path) goes to the bot and every subagent.
    Isolation: only this project's settings load (`--setting-sources project`: none of the personal plugins, hooks or
    "auto" permission mode), no MCP servers, no skills, and a tool call that would need approval is refused at once
    (`--permission-prompts none`) instead of waiting for an answer nobody gives."""
    cfg = settings()
    fmt = ["--output-format", "stream-json", "--verbose"] if stream else ["--output-format", "json"]
    cmd = ["claude", "-p", task + (f"\n\n{note}" if note else ""), *fmt, "--model", model_id(model or bot.model),
           "--append-system-prompt", system_prompt(reg, bot, report),
           "--agents", json.dumps(agents_json(reg, bot, model, note=note)),
           "--permission-mode", cfg.get("permission_mode", "acceptEdits"),
           "--permission-prompts", "none",
           "--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands",
           "--allowedTools", ",".join(ALLOWED), "--disallowedTools", ",".join(DENIED)]
    return cmd, _clean_env(cfg), cfg


# ── the data pack: numbers fetched before the bot starts, so its team reads one file instead of the web ──────────────

_EXCH = re.compile(r"\b(IDX|NASDAQ|NYSE|AMEX|BINANCE|BYBIT|FX|TVC|COMEX|NYMEX|CBOT|ICEUS):([A-Z0-9.!]{1,20})(?![A-Z0-9.!])")
_OTHER_MARKET = re.compile(r"\bidx\b|\bsaham\b|\bstocks?\b|\bshares?\b|\bcrypto|\bcoins?\b|\btokens?\b|\$")


def _macro_alias(low: str) -> str | None:
    """A forex or commodity named in plain words ("analyse gold", "is oil a buy", "eur/usd"), from the aliases in
    config/universe/. Only when nothing points at another market, so "oil stocks on IDX" stays an IDX task."""
    if _OTHER_MARKET.search(low):
        return None
    try:
        from lemma.data import instruments

        words = set(re.findall(r"[a-z]+", low.replace("/", "")))
        for market in ("commodity", "forex"):
            for r in instruments.rows(market):
                if words & {a.lower() for a in r["aliases"] if len(a) >= 3}:
                    return str(r["symbol"])
    except Exception:  # noqa: BLE001, S110 (no universe file: no macro symbol)
        pass
    return None
_DOLLAR = re.compile(r"\$([A-Za-z][A-Za-z0-9]{0,11})\b")
PACKS = ROOT / "data" / "cache" / "packs"


# Bots that build and test strategies from files: a research pack is useless to them, and paths such as
# strategies/ict-silver-bullet.yaml would otherwise look like a request about silver (COMEX:SI1!).
NO_PACK = {"strategy-lab"}
# Bots that also read the company's own website / 10-K before they start (the Brief's Stock analysis run is `research`)
DOC_BOTS = {"research"}


def find_symbol(task: str) -> str | None:
    """The one symbol a task is about, TradingView style, or None. "IDX:RAJA" as written; "$RAJA" (or "$raja") looked up
    in the symbol catalogue, in IDX first when the task says idx/indonesia, among crypto when it says crypto/coin."""
    if m := _EXCH.search(task.upper()):
        return f"{m[1]}:{m[2]}"
    m = _DOLLAR.search(task)
    if not m:
        return _macro_alias(task.lower())
    t, low = m[1].upper(), task.lower()
    prefix = "IDX:" if re.search(r"\bidx\b|indonesia|\bihsg\b|\.jk\b", low) else ""
    try:  # a failed lookup only means no pack, never a failed run
        # the catalogue loads exchange lists: only paid for when a task names a ticker
        from lemma.data import symbols

        hits = symbols.search(prefix + t, watch=[], limit=5)
        if re.search(r"crypto|coin|token|usdt\b", low):
            hits = [h for h in hits if h.get("market") == "crypto"] or hits
        for h in hits:
            if h.get("ticker") in (t, t + "USDT"):
                return str(h["symbol"])
        if hits and hits[0].get("market") in ("forex", "commodity"):  # "$XAU", "$GOLD": the alias ranks first
            return str(hits[0]["symbol"])
    except Exception:  # noqa: BLE001, S110
        pass
    # the catalogue holds ~45 IDX names; any 4-letter code in a task that says IDX is still an IDX ticker
    return f"IDX:{t}" if prefix and re.fullmatch(r"[A-Z]{4}", t) else None


def build_pack(symbol: str) -> Path:
    """The pack file for `symbol`: the research pack (lemma.research.pack, owned by the Research report) when it
    exists, else a light one with fundamentals and the last 72 hours of headlines."""
    try:
        from lemma.research import pack
        return Path(pack.write(symbol))
    except Exception:  # noqa: BLE001, S110 (a bad symbol or a down source: the light pack below still helps)
        pass
    from lemma.data import fundamentals, news
    out: dict[str, Any] = {"symbol": symbol, "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
                           "source": "Lemma light pack: Yahoo fundamentals + headlines (free sources)"}
    try:
        out["fundamentals"] = fundamentals.get(symbol)
    except Exception as e:  # noqa: BLE001 (crypto has none; a source can be down)
        out["fundamentals"] = {"error": str(e)[:200]}
    try:
        out["news"] = news.search(symbol, hours=72, limit=15)
    except Exception as e:  # noqa: BLE001
        out["news"] = {"error": str(e)[:200]}
    if all(isinstance(out[k], dict) and "error" in out[k] for k in ("fundamentals", "news")):
        raise ValueError(f"no data for {symbol}: {out['fundamentals']['error'][:120]}")  # an empty pack would mislead the bot
    path = PACKS / f"{symbol.replace(':', '-')}.lite.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    return path


def pack_note(symbol: str, path: Path) -> str:
    rel = str(path).replace(str(ROOT) + "/", "")
    return (f"Data pack for {symbol}: `{rel}` (fetched by Lemma {datetime.now(UTC):%H:%M} UTC from free sources). "
            "Read it first. Pass this path to every teammate you brief. Don't re-derive its numbers from the web.")


def prefetch(task: str, wait: float = 25.0, symbol: str | None = None) -> tuple[str | None, Path | None, str]:
    """(symbol, pack path, error) for a task (pass `symbol` when it is already known). Bounded: a slow source costs at
    most `wait` seconds, then the bot starts without a pack."""
    symbol = symbol or find_symbol(task)
    if symbol is None:
        return None, None, ""
    box: dict[str, Any] = {}

    def work() -> None:
        try:
            box["path"] = build_pack(symbol)
        except Exception as e:  # noqa: BLE001
            box["error"] = str(e)[:200]

    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(wait)
    if "path" in box:
        return symbol, box["path"], ""
    return symbol, None, box.get("error", f"took longer than {wait:.0f}s")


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
    note = ""
    if not dry_run and bot.id not in NO_PACK:
        symbol, path, _ = prefetch(task)
        note = pack_note(symbol, path) if symbol and path else ""
    cmd, env, cfg = _command(reg, bot, task, model, report, note=note)
    if dry_run:
        shown = [c if len(c) < 120 else c[:117] + "…" for c in cmd]
        return {"ok": True, "backend": cfg.get("backend"), "cmd": shown,
                "subagents": list(agents_json(reg, bot, model)), "model": model or bot.model}
    if not shutil.which("claude"):
        return {"ok": False, "error": "Claude Code CLI not found. Install Claude Code, run `claude` once "
                                      "and /login with your Claude subscription."}
    started = datetime.now(UTC)
    proc = subprocess.run(cmd, env=env, cwd=ROOT, capture_output=True, text=True, timeout=timeout, check=False)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        data = {"result": proc.stdout.strip(), "stderr": proc.stderr.strip()[-2000:]}
    data["ok"] = proc.returncode == 0
    if cfg.get("log_runs", True):
        log = runs_dir() / f"{started:%Y%m%d-%H%M%S}-{bot_id}.json"
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(json.dumps({"bot": bot_id, "task": task, "started": started.isoformat(),
                                   "seconds": round((datetime.now(UTC) - started).total_seconds(), 1),
                                   "returncode": proc.returncode, "output": data}, indent=2, default=str))
    return data


def ask(prompt: str, system: str, *, model: str = "haiku", timeout: int = 120) -> dict[str, Any]:
    """One small question, no tools, no bot: for app features that need a few sentences (the news summary). Runs in an
    empty folder with its own short system prompt, so neither CLAUDE.md nor the default system prompt is sent: the
    call costs the prompt and the answer, nothing more. Returns {"text", "cost_usd", "duration_s"} or raises."""
    if not shutil.which("claude"):
        raise RuntimeError("Claude Code CLI not found. Install Claude Code, run `claude` once and /login.")
    cfg = settings()
    cwd = ROOT / "data" / "cache" / "claude-ask"
    cwd.mkdir(parents=True, exist_ok=True)
    cmd = ["claude", "-p", prompt, "--model", model_id(model), "--output-format", "json", "--system-prompt", system,
           "--tools", "", "--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands",
           "--permission-prompts", "none", "--no-session-persistence"]
    proc = subprocess.run(cmd, env=_clean_env(cfg), cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        data = {}
    text = str(data.get("result") or "").strip()
    if proc.returncode != 0 or data.get("is_error") or not text:
        raise RuntimeError((text or proc.stderr.strip() or "the Claude CLI gave no answer")[-300:])
    return {"text": text, "cost_usd": data.get("total_cost_usd"), "duration_s": round((data.get("duration_ms") or 0) / 1000, 1)}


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
        if " lemma news" in cmd:
            return {"kind": "crawl", "label": "Collecting headlines", "detail": _short(cmd)}
        if " lemma fundamentals" in cmd:
            return {"kind": "crawl", "label": "Pulling company data", "detail": _short(cmd)}
        if " lemma backtest" in cmd:
            return {"kind": "compute", "label": "Running a backtest", "detail": _short(cmd)}
        return {"kind": "compute", "label": "Running a command", "detail": _short(inp.get("description") or cmd)}
    return {"kind": "tool", "label": "Using " + name.replace("mcp__", "").replace("__", " · "), "detail": ""}


def normalize_stream(lines: Iterable[str]) -> Iterator[dict[str, Any]]:
    """Claude Code's `--output-format stream-json` lines to the Desk's events: step (a tool call starts), step_done, think,
    say (the bot is writing; only the length, never the text) and, last, result. A step carries its whole `target` (and
    a Write/Edit the lines written), step_done the call's `out` (_output), think the thinking text when the model sends
    it. Events from a teammate carry its name in `sub`. Lines that are not JSON, and event types we do not use (hooks, init, rate limits), are skipped; so is a
    line of an unexpected shape (a system event's `message` can be plain text): one odd line must not end the run."""
    teammates: dict[str, str] = {}  # id of an Agent call -> the teammate it started
    tools: dict[str, str] = {}  # id of any tool call -> the tool's name, to read its result
    for line in lines:
        try:
            ev = json.loads(line)
        except (json.JSONDecodeError, TypeError):
            continue
        if not isinstance(ev, dict):
            continue
        try:
            yield from _events(ev, teammates, tools)
        except (AttributeError, TypeError, ValueError, KeyError):
            continue


_CAP = 160  # characters kept of one line of tool output
_NUMBERED = re.compile(r"^\s*(\d+)(?:\t|→)(.*)$")  # a Read result line: "12\ttext" (older CLIs: "    12→text")
_NOTE = re.compile(r"(?:^|/)(vault/[^:\n]+?\.md)\b")  # a vault note's path in a Grep or Glob line


def _cut(s: str) -> str:
    return s if len(s) <= _CAP else s[: _CAP - 1] + "…"


def _target(inp: dict[str, Any]) -> str:
    """The whole thing a tool call works on (a step's `detail` is cut to 90 characters): the file, query, address,
    pattern or command, with the repo's own path made relative so a vault note reads `vault/…`."""
    for key in ("file_path", "query", "url", "pattern", "command"):
        if inp.get(key):
            return str(inp[key]).replace(str(ROOT) + "/", "")[:400]
    return ""


def _text_of(content: Any) -> str:
    """A tool_result's text: a plain string, or the text blocks of a list (an image block has none)."""
    if isinstance(content, list):
        return "\n".join(str(b.get("text", "")) for b in content if isinstance(b, dict) and b.get("type") == "text")
    return str(content or "")


def _output(tool: str, content: Any) -> dict[str, Any] | None:
    """What a finished tool call gave back, cut down for the live view (formats checked on real Claude Code transcripts,
    2026-12-04): a note's lines and the first one's number (Read), result titles and addresses (WebSearch, its
    `Links: [...]` JSON), matches or files (Grep, Glob), the start of a fetched page (WebFetch), the end of a command's
    output (Bash). Vault notes a Grep or Glob found go in `notes`, for the brain view. None when there is nothing to show."""
    text = _text_of(content)
    if not text.strip():
        return None
    rows = text.splitlines()
    if tool == "Read":
        numbered = [m for m in (_NUMBERED.match(r) for r in rows) if m]
        if numbered:
            return {"start": int(numbered[0].group(1)), "lines": [_cut(m.group(2)) for m in numbered[:80]]}
        return {"lines": [_cut(r) for r in rows[:80]]}
    if tool == "WebSearch":
        at = text.find("Links: [")
        if at < 0:
            return None
        try:
            links, _ = json.JSONDecoder().raw_decode(text[at + len("Links: "):])
        except ValueError:
            return None
        got = [{"title": _cut(str(x.get("title") or x["url"])), "url": str(x["url"])}
               for x in links if isinstance(x, dict) and x.get("url")]
        return {"links": got[:8]} if got else None
    filled = [r for r in rows if r.strip()]
    if tool == "Bash":
        return {"lines": [_cut(r) for r in filled[-14:]]}
    if tool in ("Grep", "Glob"):
        notes = list(dict.fromkeys(m.group(1) for m in (_NOTE.search(r) for r in filled) if m))
        return {"lines": [_cut(r.replace(str(ROOT) + "/", "")) for r in filled[:30]], **({"notes": notes[:60]} if notes else {})}
    if tool == "WebFetch":
        return {"lines": [_cut(r) for r in filled[:30]]}
    return None


def _events(ev: dict[str, Any], teammates: dict[str, str], tools: dict[str, str]) -> Iterator[dict[str, Any]]:
    """The Desk events of one stream-json line (see normalize_stream)."""
    kind = ev.get("type")
    sub = teammates.get(str(ev.get("parent_tool_use_id") or ""))
    msg = ev.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
    if kind == "assistant":
        for b in blocks:
            if b.get("type") == "tool_use":
                name, inp = str(b.get("name", "")), b.get("input") or {}
                info = describe_tool(name, inp)
                if info.get("child"):
                    teammates[str(b.get("id"))] = info["child"]
                tools[str(b.get("id"))] = name
                target = _target(inp)
                written = str(inp.get("content") or inp.get("new_string") or "") if name in ("Write", "Edit") else ""
                yield {"type": "step", "id": b.get("id"), "tool": b.get("name"), "sub": sub,
                       **{k: v for k, v in info.items() if k != "child"},
                       **({"target": target} if target else {}),
                       **({"lines": [_cut(r) for r in written.splitlines()[:40]]} if written.strip() else {})}
            elif b.get("type") == "thinking":
                text = " ".join(str(b.get("thinking", "")).split())  # often empty: the model may not send its thinking
                yield {"type": "think", "sub": sub, **({"text": text[-700:]} if text else {})}
            elif b.get("type") == "text" and str(b.get("text", "")).strip():
                yield {"type": "say", "chars": len(str(b["text"])), "sub": sub}
    elif kind == "user":
        for b in blocks:
            if b.get("type") == "tool_result":
                out = None if b.get("is_error") else _output(tools.get(str(b.get("tool_use_id")), ""), b.get("content"))
                yield {"type": "step_done", "id": b.get("tool_use_id"), "ok": not b.get("is_error"), **({"out": out} if out else {})}
    elif kind == "result":
        yield {"type": "result", "ok": ev.get("subtype") == "success" and not ev.get("is_error"),
               "result": str(ev.get("result", "")), "duration_s": round((ev.get("duration_ms") or 0) / 1000, 1),
               "cost_usd": ev.get("total_cost_usd"), "raw": ev}


RUNS: dict[str, dict[str, Any]] = {}  # live runs by id: {"stop": Event, "proc": Popen | None}, for the Stop button


def stop_run(run_id: str) -> bool:
    """Stop a live run, also while its data pack is still being fetched. False when no run has that id."""
    rec = RUNS.get(run_id)
    if rec is None:
        return False
    rec["stop"].set()
    if rec["proc"] is not None:
        rec["proc"].kill()
    return True


# Runs started from the app. A thread of ours owns each one and keeps its events, so a run goes on when the page is
# reloaded or closed, and the page picks it up again from the list (2026-12-24). Only Stop, or the end of the app, cuts it.
LIVE: dict[str, dict[str, Any]] = {}
LIVE_KEEP_S = 900  # a finished run stays this long, for a page that was away when it ended


def start_live(bot_id: str, task: str) -> str:
    """Start a bot run that belongs to the server and return its key for `live_events`."""
    now = time.time()
    for k in [k for k, r in list(LIVE.items()) if r["ended"] and now - r["ended"] > LIVE_KEEP_S]:
        LIVE.pop(k, None)
    key = uuid.uuid4().hex[:12]
    run: dict[str, Any] = {"bot": bot_id, "task": task, "started": now, "ended": None, "events": []}
    LIVE[key] = run

    def add(ev: dict[str, Any]) -> None:
        run["events"].append({**ev, "t": int(time.time() * 1000)})

    def work() -> None:
        try:
            for ev in stream_bot(bot_id, task, report=True):
                add(ev)
        except Exception as e:  # noqa: BLE001 - a run must end with an event the UI can show, never a silent cut
            add({"type": "error", "status": 500, "message": f"The run broke on the server ({type(e).__name__}: "
                                                            f"{str(e)[:200]}). The backend log has the details."})
        finally:
            run["ended"] = time.time()

    threading.Thread(target=work, daemon=True, name=f"bot-run-{bot_id}").start()
    return key


def live_events(key: str, after: int = 0) -> dict[str, Any] | None:
    """What a live run did after its first `after` events, and whether it is over. None for an unknown key."""
    run = LIVE.get(key)
    if run is None:
        return None
    ended = run["ended"] is not None  # read first: an event that lands in between is then sent with the next question
    return {"events": run["events"][after:], "ended": ended}


def live_runs() -> list[dict[str, Any]]:
    """The runs still going, oldest first."""
    return [{"key": k, "bot": r["bot"], "task": r["task"], "started": r["started"]} for k, r in list(LIVE.items()) if not r["ended"]]


def stop_all() -> None:
    """The app is closing: no Claude process may outlive it."""
    for run_id in list(RUNS):
        stop_run(run_id)


def _company_docs(symbol: str, stop: threading.Event) -> Iterator[dict[str, Any]]:
    """The company's own documents (research/company_docs.py) as a Desk step: a `doc` event per page as it is read, with
    its marked lines, so the live view draws the real text."""
    from lemma.research import company_docs

    yield {"type": "step", "id": "docs", "tool": "docs", "kind": "crawl", "label": "Reading the company's own documents",
           "detail": "latest 10-K and website" if company_docs.market(symbol) == "us" else "website, LK, annual report, PDFs",
           "sub": None}
    pages = found = 0
    why = ""
    try:
        for d in company_docs.read(symbol, stop=stop):
            pages += "error" not in d
            found += d.get("found", 0)
            yield {"type": "doc", "id": "docs", **d}
    except Exception as e:  # noqa: BLE001 - a site that is down never fails the run
        why = f"{type(e).__name__}: {str(e)[:120]}"
    yield {"type": "step_done", "id": "docs", "ok": pages > 0,
           "detail": why or f"{pages} page{'' if pages == 1 else 's'} read, {found} lines marked"}


def _span(seconds: int) -> str:
    return f"{seconds // 60} minutes" if seconds >= 120 else f"{seconds} seconds"


def stream_bot(bot_id: str, task: str, *, model: str | None = None, report: bool = False, timeout: int = 1800,
               stall: int | None = None) -> Iterator[dict[str, Any]]:
    """Run a bot like run_bot, but yield what it does as it goes (see normalize_stream). Always ends with a `result` or an
    `error` event. Closing the generator stops the Claude process.
    Before the bot starts, the data pack for the symbol the task names is fetched (a `step` the Desk shows).
    `stall`: seconds without a single event before the run is stopped as stuck (default `agents.stall_seconds`, 600 =
    the longest a single shell command may run, so a working run is never cut)."""
    reg = Registry.load(ROOT)
    bot = reg.bots.get(bot_id)
    if bot is None:
        raise ValueError(f"unknown bot '{bot_id}'. Options: {', '.join(reg.bots)}")
    if not shutil.which("claude"):
        yield {"type": "error", "status": 502, "message": "Claude Code CLI not found. Install Claude Code, run `claude` once and /login with your Claude subscription."}
        return
    run_id = uuid.uuid4().hex[:12]
    rec: dict[str, Any] = {"stop": threading.Event(), "proc": None}
    RUNS[run_id] = rec
    started = datetime.now(UTC)
    log = runs_dir() / f"{started:%Y%m%d-%H%M%S}-{bot_id}-{run_id}.json"
    saved: dict[str, Any] = {"bot": bot_id, "task": task, "started": started.isoformat(), "run_id": run_id, "status": "running"}
    keep = settings().get("log_runs", True)
    if keep:
        run_log.write(log, saved)  # the question first: it stays in the history whatever happens to the run
    saved["status"] = "cut"  # until an answer or an error arrives
    try:
        yield {"type": "start", "bot": bot_id, "model": model or bot.model, "team": list(bot.subagents), "run_id": run_id}
        for ev in _stream(reg, bot, task, model, report, timeout, stall, run_id, rec):
            if ev["type"] == "result":
                ev["duration_s"] = round((datetime.now(UTC) - started).total_seconds(), 1)  # Claude Code counts its last turn only
                saved |= {"status": "done" if ev["ok"] else "error", "seconds": ev["duration_s"], "returncode": rec["proc"].returncode, "output": ev["raw"],
                          **({} if ev["ok"] else {"error": ev["result"] or "The bot finished without an answer."})}
                ev = {k: v for k, v in ev.items() if k != "raw"}
            elif ev["type"] == "error":
                saved |= {"status": "stopped" if ev["status"] == 499 else "error", "error": ev["message"]}
            if keep and saved["status"] != "cut":
                run_log.write(log, saved)  # before the event goes out: the Desk reads the list again when it arrives
            yield ev
    except Exception as e:
        saved |= {"status": "error", "error": f"The run broke on the server ({type(e).__name__}: {str(e)[:200]})."}
        if keep:
            run_log.write(log, saved)
        raise
    finally:
        if keep and saved["status"] == "cut":
            run_log.write(log, saved)
        RUNS.pop(run_id, None)
        if rec["proc"] is not None and rec["proc"].poll() is None:
            rec["proc"].kill()


def _stream(reg: Registry, bot: Bot, task: str, model: str | None, report: bool, timeout: int, stall: int | None,
            run_id: str, rec: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """The body of stream_bot, after its `start` event. `rec["stop"]` is set by the Stop button."""
    note = ""
    symbol = None if bot.id in NO_PACK else find_symbol(task)
    if symbol is not None:
        yield {"type": "step", "id": "pack", "tool": "pack", "kind": "crawl", "label": "Gathering the data pack",
               "detail": "fundamentals, prices and headlines from free sources", "sub": None}
        _, path, why = prefetch(task, symbol=symbol)
        note = pack_note(symbol, path) if path else ""
        yield {"type": "step_done", "id": "pack", "ok": bool(note), **({"detail": why} if why else {})}
    if rec["stop"].is_set():
        yield {"type": "error", "status": 499, "message": "You stopped the run."}
        return
    if symbol is not None and bot.id in DOC_BOTS:
        from lemma.research import company_docs

        if company_docs.market(symbol):
            yield from _company_docs(symbol, rec["stop"])
            note = " ".join(x for x in (note, company_docs.note(symbol)) if x)
            if rec["stop"].is_set():
                yield {"type": "error", "status": 499, "message": "You stopped the run."}
                return
    cmd, env, cfg = _command(reg, bot, task, model, report, stream=True, note=note)
    stall = stall or int(cfg.get("stall_seconds", 600))
    with tempfile.TemporaryFile("w+") as err:  # the CLI's own messages, read only if the run fails
        proc = subprocess.Popen(cmd, env=env, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err,
                                text=True, bufsize=1)
        rec["proc"] = proc
        if rec["stop"].is_set():  # Stop pressed between the check above and the start
            proc.kill()
        timed_out, stalled = threading.Event(), threading.Event()
        last = [time.monotonic()]

        start_t = time.monotonic()

        def watch() -> None:  # the whole run is capped at `timeout`; a run with no events for `stall` seconds is stuck
            while proc.poll() is None:
                now = time.monotonic()
                flag = timed_out if now - start_t > timeout else stalled if now - last[0] > stall else None
                if flag is not None:
                    flag.set()
                    proc.kill()
                    return
                time.sleep(1)

        def lines() -> Iterator[str]:
            for raw in proc.stdout:  # type: ignore[union-attr]
                last[0] = time.monotonic()
                yield raw

        threading.Thread(target=watch, daemon=True).start()
        final: dict[str, Any] | None = None
        doing = "starting up"  # the last thing the bot began, for the stuck message
        try:
            for ev in normalize_stream(lines()):
                if ev["type"] == "result":
                    final = ev
                    continue
                if ev["type"] == "step":
                    doing = f"{ev['label']} ({ev['detail']})" if ev.get("detail") else ev["label"]
                yield ev
            proc.wait()
        finally:
            if proc.poll() is None:
                proc.kill()
        if rec["stop"].is_set() and final is None:  # an answer that landed just before Stop still counts
            yield {"type": "error", "status": 499, "message": "You stopped the run."}
            return
        if stalled.is_set():
            yield {"type": "error", "status": 504, "message": f"No progress for {_span(stall)} while: {doing}. The run was stopped as stuck."}
            return
        if timed_out.is_set():
            yield {"type": "error", "status": 504, "message": "The bot run timed out. Try a narrower task."}
            return
        if final is None:
            err.seek(0)
            yield {"type": "error", "status": 502, "message": "The bot run failed: " + (err.read().strip()[-300:] or "the Claude CLI exited without an answer")}
            return
        yield final


def runs_dir() -> Path:
    """Where every bot run is kept (core/run_log.py)."""
    return ROOT / settings_path("run_logs")


def settings_path(key: str) -> str:
    cfg = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
    return cfg.get("paths", {}).get(key, "logs/runs")


def sync_claude_agents() -> list[str]:
    """Export every subagent as a Claude Code project subagent so you can call them in VS Code."""
    reg = Registry.load(ROOT)
    dst = ROOT / ".claude" / "agents" / "lemma"
    dst.mkdir(parents=True, exist_ok=True)
    written = []
    for bot in reg.bots.values():
        for name, spec in agents_json(reg, bot, borrowed=False).items():  # a borrowed one is its owner's file
            front = {"name": name, "description": f"[Lemma · {bot.name}] {spec['description']}",
                     "tools": ", ".join(spec["tools"]), "model": spec["model"]}
            body = ("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=1000) +
                    "---\n<!-- GENERATED by `make sync-claude` from agents/" + bot.id +
                    ". Edit the source file, not this one. -->\n\n" + spec["prompt"] + "\n")
            path = dst / f"{name}.md"
            path.write_text(body, encoding="utf-8")
            written.append(str(path.relative_to(ROOT)))
    return written
