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


def test_a_failed_result_is_not_ok():
    out = list(cli.normalize_stream([ev(type="result", subtype="error_max_turns", is_error=True, result="")]))
    assert out[0]["ok"] is False
