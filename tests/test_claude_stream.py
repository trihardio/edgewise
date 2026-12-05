import json

from edgewise.core import claude_cli as cli


def ev(**fields):
    return json.dumps(fields)


def test_describe_tool_picks_an_activity_for_each_tool():
    assert cli.describe_tool("WebFetch", {"url": "https://www.reuters.com/markets/x"}) == {
        "kind": "crawl", "label": "Reading a web page", "detail": "www.reuters.com"}
    assert cli.describe_tool("WebSearch", {"query": "BBRI earnings"})["kind"] == "search"
    read = cli.describe_tool("Read", {"file_path": str(cli.ROOT / "vault/20-Markets/IDX.md")})
    assert read["kind"] == "read" and read["detail"] == "vault/20-Markets/IDX.md"
    assert cli.describe_tool("Grep", {"pattern": "ARA"})["kind"] == "scan"
    assert cli.describe_tool("Edit", {"file_path": "x"})["kind"] == "write"
    assert cli.describe_tool("Bash", {"command": ".venv/bin/python -m edgewise news idx"})["label"] == "Collecting headlines"
    assert cli.describe_tool("Bash", {"command": "make test"})["kind"] == "compute"
    assert cli.describe_tool("Agent", {"subagent_type": "research-technicals"})["child"] == "research-technicals"
    assert cli.describe_tool("mcp__x__y", {})["kind"] == "tool"


def test_normalize_stream_follows_a_run_with_a_teammate():
    lines = [
        "not json\n",
        ev(type="system", subtype="init"),
        ev(type="assistant", parent_tool_use_id=None, message={"content": [{"type": "thinking", "thinking": "..."}]}),
        ev(type="assistant", parent_tool_use_id=None, message={"content": [
            {"type": "tool_use", "id": "t1", "name": "Agent", "input": {"subagent_type": "research-technicals"}}]}),
        ev(type="assistant", parent_tool_use_id="t1", message={"content": [
            {"type": "tool_use", "id": "t2", "name": "WebSearch", "input": {"query": "BBRI"}}]}),
        ev(type="user", parent_tool_use_id="t1", message={"content": [{"type": "tool_result", "tool_use_id": "t2", "is_error": True}]}),
        ev(type="assistant", parent_tool_use_id=None, message={"content": [{"type": "text", "text": "hello"}]}),
        ev(type="result", subtype="success", is_error=False, result="done", duration_ms=4621, total_cost_usd=0.012),
    ]
    out = list(cli.normalize_stream(lines))
    assert [e["type"] for e in out] == ["think", "step", "step", "step_done", "say", "result"]
    assert out[1]["kind"] == "delegate" and out[1]["sub"] is None
    assert out[2]["detail"] == "BBRI" and out[2]["sub"] == "research-technicals"  # work done by the teammate is tagged with its name
    assert out[3] == {"type": "step_done", "id": "t2", "ok": False}
    assert out[4] == {"type": "say", "chars": 5, "sub": None}  # the text itself is never sent, only its length
    assert out[5]["ok"] is True and out[5]["result"] == "done" and out[5]["duration_s"] == 4.6


def test_the_live_view_gets_what_each_tool_gave_back():
    # result formats as Claude Code writes them (checked on real transcripts, 2026-12-04)
    note = str(cli.ROOT / "vault/20-Markets/IDX.md")
    links = '[{"title":"BUMI Q3","url":"https://idx.co.id/a"},{"title":"","url":"https://kontan.co.id/b"},{"title":"no url"}]'
    lines = [
        ev(type="assistant", message={"content": [{"type": "thinking", "thinking": "  check   the gate\nfirst "}]}),
        ev(type="assistant", message={"content": [{"type": "thinking", "thinking": ""}]}),
        ev(type="assistant", message={"content": [
            {"type": "tool_use", "id": "r", "name": "Read", "input": {"file_path": note}},
            {"type": "tool_use", "id": "s", "name": "WebSearch", "input": {"query": "BUMI royalty"}},
            {"type": "tool_use", "id": "g", "name": "Grep", "input": {"pattern": "breadth"}},
            {"type": "tool_use", "id": "b", "name": "Bash", "input": {"command": "make test"}},
            {"type": "tool_use", "id": "w", "name": "Write", "input": {"file_path": "vault/x.md", "content": "# Title\nbody"}}]}),
        ev(type="user", message={"content": [
            {"type": "tool_result", "tool_use_id": "r", "content": "12\t# IDX\n13\tBreadth gate\n<system-reminder>x</system-reminder>"},
            {"type": "tool_result", "tool_use_id": "s", "content": f'Web search results for query: "BUMI royalty"\n\nLinks: {links}\n\nSummary'},
            {"type": "tool_result", "tool_use_id": "g", "content": [{"type": "text", "text": f"Found 2 files\n{note}\nconfig/risk.yaml"}]},
            {"type": "tool_result", "tool_use_id": "b", "content": "\n".join(f"line {i}" for i in range(20))},
            {"type": "tool_result", "tool_use_id": "w", "content": "ok", "is_error": True}]}),
    ]
    out = list(cli.normalize_stream(lines))
    assert out[0] == {"type": "think", "sub": None, "text": "check the gate first"}
    assert out[1] == {"type": "think", "sub": None}  # no text sent: none invented
    read, search, _grep, _bash, write = out[2:7]
    assert read["target"] == "vault/20-Markets/IDX.md" and search["target"] == "BUMI royalty"
    assert write["lines"] == ["# Title", "body"]
    done = {e["id"]: e for e in out[7:]}
    assert done["r"]["out"] == {"start": 12, "lines": ["# IDX", "Breadth gate"]}  # the reminder is not a line of the note
    assert done["s"]["out"] == {"links": [{"title": "BUMI Q3", "url": "https://idx.co.id/a"},
                                          {"title": "https://kontan.co.id/b", "url": "https://kontan.co.id/b"}]}
    assert done["g"]["out"]["notes"] == ["vault/20-Markets/IDX.md"]
    assert done["g"]["out"]["lines"][1] == "vault/20-Markets/IDX.md"
    assert done["b"]["out"]["lines"] == [f"line {i}" for i in range(6, 20)]  # the end of a command's output
    assert done["w"] == {"type": "step_done", "id": "w", "ok": False}  # a failed call sends no output


def test_a_failed_result_is_not_ok():
    out = list(cli.normalize_stream([ev(type="result", subtype="error_max_turns", is_error=True, result="")]))
    assert out[0]["ok"] is False


# ── the stuck-run fix (2026-11-24) ───────────────────────────


def test_bots_never_inherit_another_claude_session(monkeypatch):
    """A bot started from an API launched inside a Claude Code tab must not join that tab (its permission prompts went
    there and waited forever)."""
    for k, v in {"CLAUDECODE": "1", "CLAUDE_CODE_CHILD_SESSION": "1", "CLAUDE_CODE_SESSION_ATTENDED": "1",
                 "CLAUDE_CODE_MESSAGING_SOCKET": "/tmp/x.sock", "CLAUDE_CODE_ENTRYPOINT": "claude-vscode",
                 "VSCODE_PID": "1", "AI_AGENT": "x", "CLAUDE_CODE_OAUTH_TOKEN": "keep-me", "ANTHROPIC_API_KEY": "k"}.items():
        monkeypatch.setenv(k, v)
    env = cli._clean_env({"backend": "claude-subscription"})
    assert not [k for k in env if k.startswith(("CLAUDE_CODE_SESSION", "CLAUDE_CODE_CHILD", "CLAUDE_CODE_MESSAGING", "VSCODE_"))]
    assert "CLAUDECODE" not in env and "AI_AGENT" not in env and "ANTHROPIC_API_KEY" not in env
    assert env["CLAUDE_CODE_OAUTH_TOKEN"] == "keep-me" and "PATH" in env


def test_command_is_isolated_and_never_waits_for_approval():
    reg = cli.Registry.load(cli.ROOT)
    cmd, _, _ = cli._command(reg, reg.bots["research"], "task", None, True, stream=True, note="PACK NOTE")
    joined = " ".join(cmd)
    assert "--permission-prompts none" in joined and "--setting-sources project" in joined
    assert "--strict-mcp-config" in cmd and "--disable-slash-commands" in cmd
    assert cmd[2].endswith("PACK NOTE")
    agents = json.loads(cmd[cmd.index("--agents") + 1])
    assert all(a["prompt"].endswith("PACK NOTE") and "Speed rules" in a["prompt"] for a in agents.values())


def test_find_symbol(monkeypatch):
    from edgewise.data import symbols
    monkeypatch.setattr(symbols, "search", lambda q, watch, limit=12: (
        [{"symbol": "BINANCE:SOLUSDT", "ticker": "SOLUSDT", "name": "Solana", "market": "crypto"}] if q == "SOL" else []))
    assert cli.find_symbol("research IDX:BBRI") == "IDX:BBRI"
    assert cli.find_symbol("analyse the idx stock $RAJA") == "IDX:RAJA"  # not in the catalogue, still an IDX code
    assert cli.find_symbol("is $sol a buy") == "BINANCE:SOLUSDT"
    assert cli.find_symbol("screen alts and memecoins") is None
    assert cli.find_symbol("what about $ZZZZQ") is None


def _fake_run(monkeypatch, code: str):
    import sys
    monkeypatch.setattr(cli.shutil, "which", lambda _: "/bin/true")
    monkeypatch.setattr(cli, "_command", lambda *a, **k: ([sys.executable, "-c", code], dict(cli.os.environ), {}))


def test_a_silent_run_is_stopped_as_stuck(monkeypatch):
    _fake_run(monkeypatch, "import time; time.sleep(30)")
    out = list(cli.stream_bot("research", "hello", stall=2))
    assert out[0]["type"] == "start" and out[0]["run_id"]
    assert out[-1]["type"] == "error" and out[-1]["status"] == 504 and "No progress" in out[-1]["message"]


def test_stop_ends_a_live_run(monkeypatch):
    import threading
    _fake_run(monkeypatch, "import time; time.sleep(30)")
    events = cli.stream_bot("research", "hello", stall=60)
    start = next(events)
    threading.Timer(1.0, lambda: cli.stop_run(start["run_id"])).start()
    rest = list(events)
    assert rest[-1] == {"type": "error", "status": 499, "message": "You stopped the run."}
    assert cli.stop_run(start["run_id"]) is False  # gone once it ended


def test_stop_route_404s_for_an_unknown_run():
    from fastapi.testclient import TestClient

    import edgewise.api.app as api
    assert TestClient(api.app).post("/api/bots/runs/nope/stop").status_code == 404


def test_stop_works_while_the_pack_is_fetched(monkeypatch):
    import threading
    import time
    _fake_run(monkeypatch, "print('{}')")
    monkeypatch.setattr(cli, "find_symbol", lambda task: "IDX:RAJA")
    monkeypatch.setattr(cli, "prefetch", lambda task, wait=25.0, symbol=None: (time.sleep(1.5), (symbol, None, "slow"))[1])
    events = cli.stream_bot("research", "x", stall=60)
    start = next(events)
    threading.Timer(0.3, lambda: cli.stop_run(start["run_id"])).start()
    rest = list(events)
    assert rest[0]["id"] == "pack" and rest[1] == {"type": "step_done", "id": "pack", "ok": False, "detail": "slow"}
    assert rest[-1]["status"] == 499 and start["run_id"] not in cli.RUNS


def test_a_broken_symbol_lookup_never_fails_the_run(monkeypatch):
    from edgewise.data import symbols
    monkeypatch.setattr(symbols, "search", lambda *a, **k: [{"oops": 1}])
    assert cli.find_symbol("look at $ABCD please") is None


def test_python_in_a_bot_run_is_the_projects():
    env = cli._clean_env({})
    assert env["PATH"].split(cli.os.pathsep)[0] == str(cli.ROOT / ".venv" / "bin")


def test_find_symbol_for_forex_and_commodities():
    assert cli.find_symbol("analyse gold") == "COMEX:GC1!"
    assert cli.find_symbol("research COMEX:GC1! now") == "COMEX:GC1!"
    assert cli.find_symbol("eur/usd outlook") == "FX:EURUSD"
    assert cli.find_symbol("dollar index view TVC:DXY") == "TVC:DXY"
    assert cli.find_symbol("oil stocks on IDX") is None  # another market is named: no macro guess


def test_a_research_run_reads_the_company_documents_before_the_bot_starts(monkeypatch):
    """2026-12-04: the Brief's Stock analysis run shows each company page it read (the Desk draws the marked text) and
    the bot's brief names the file."""
    from edgewise.research import company_docs

    _fake_run(monkeypatch, "print('{}')")
    monkeypatch.setattr(cli, "find_symbol", lambda task: "IDX:ACME")
    monkeypatch.setattr(cli, "prefetch", lambda task, wait=25.0, symbol=None: (symbol, None, "no pack"))
    page = {"url": "https://acme.co.id", "title": "Acme", "source": "company website", "lines": ["x"], "hits": [], "found": 3, "tally": {}}
    monkeypatch.setattr(company_docs, "read", lambda symbol, stop=None: iter([page, {"url": "https://acme.co.id/b", "source": "company website", "error": "HTTP 404"}]))
    monkeypatch.setattr(company_docs, "note", lambda symbol: "Company documents for IDX:ACME")
    seen = {}
    monkeypatch.setattr(cli, "_command", lambda reg, bot, task, model, report, stream, note: seen.update(note=note) or (
        [__import__("sys").executable, "-c", "print('{}')"], dict(cli.os.environ), {}))
    ev = list(cli.stream_bot("research", "x", stall=60))
    docs = [e for e in ev if e.get("id") == "docs"]
    assert [e["type"] for e in docs] == ["step", "doc", "doc", "step_done"]
    assert docs[1]["url"] == "https://acme.co.id" and docs[2]["error"] == "HTTP 404"
    assert docs[-1] == {"type": "step_done", "id": "docs", "ok": True, "detail": "1 page read, 3 lines marked"}
    assert seen["note"] == "Company documents for IDX:ACME"


def test_strategy_lab_runs_skip_the_research_pack(monkeypatch):
    """A Strategy Lab task naming strategies/ict-silver-bullet.yaml must not fetch a silver research pack."""
    from edgewise.core import claude_cli as cc

    called = []
    monkeypatch.setattr(cc, "prefetch", lambda *a, **k: called.append(a) or (None, None, ""))
    monkeypatch.setattr(cc, "find_symbol", lambda task: called.append(task) or "COMEX:SI1!")
    out = cc.run_bot("strategy-lab", "Improve strategy: strategies/ict-silver-bullet.yaml (latest result none)", dry_run=True)
    assert called == [] and out is not None


def test_an_event_with_a_text_message_does_not_end_the_run(monkeypatch):
    """2026-11-25: a Strategy Lab run started a background command; the CLI then sent an event whose `message` is
    plain text, normalize_stream raised AttributeError, the stream was cut without an error event and the UI said
    "The run ended before the bot gave an answer". Odd lines are now skipped and the run reaches its result."""
    lines = [
        ev(type="system", subtype="task_started", message="Command running in background with ID: bt4wxypry"),
        ev(type="assistant", message="not a dict"),
        ev(type="user", message={"content": "plain text, not blocks"}),
        ev(type="assistant", message={"content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": "oops"}]}),
        ev(type="result", subtype="success", result="done", duration_ms=1200),
    ]
    out = list(cli.normalize_stream(lines))
    assert [e["type"] for e in out] == ["result"] and out[0]["ok"] and out[0]["result"] == "done"
    script = "import json\n" + "".join(f"print({line!r})\n" for line in lines)
    _fake_run(monkeypatch, script)
    events = list(cli.stream_bot("strategy-lab", "improve a strategy", stall=30))
    assert events[-1]["type"] == "result" and events[-1]["ok"]


def test_a_server_error_mid_stream_reaches_the_ui_as_an_error_event(monkeypatch):
    from fastapi.testclient import TestClient

    from edgewise.api.app import app

    def broken(*a, **k):
        yield {"type": "start", "bot": "strategy-lab", "run_id": "x"}
        raise RuntimeError("boom")
    monkeypatch.setattr(cli, "stream_bot", broken)
    r = TestClient(app).post("/api/bots/strategy-lab/stream", json={"task": "x"}, headers={"Origin": "http://localhost:5173"})
    last = json.loads(r.text.strip().splitlines()[-1])
    assert last["type"] == "error" and last["status"] == 500 and "RuntimeError: boom" in last["message"]
