"""Market knowledge wired to the agents: `knowledge:`, tool `notes:`, the unwired-note warning, the prompt block,
the canvas and the hook."""

import json
import subprocess
import sys
from pathlib import Path

import yaml

from edgewise.core import claude_cli
from edgewise.core.registry import KNOWLEDGE_USES, ROOT, Registry, knowledge_family, parse_knowledge


def _mini(tmp_path: Path, agent_knowledge: dict, tool_notes: dict | None = None) -> Registry:
    """A one-bot framework with a three-note vault."""
    (tmp_path / "config").mkdir(parents=True)
    (tmp_path / "config" / "settings.yaml").write_text("{}")
    (tmp_path / "config" / "tools.yaml").write_text(yaml.safe_dump(
        {"quant.vix": {"desc": "VIX", "impl": "x:y", "status": "ready", **({"notes": tool_notes} if tool_notes else {})}}))
    bot = tmp_path / "agents" / "b"
    (bot / "subagents").mkdir(parents=True)
    (bot / "prompt.md").write_text("lead")
    (bot / "agent.yaml").write_text(yaml.safe_dump({"id": "b", "name": "B", "tools": ["quant.vix"], "subagents": ["s"],
                                                    "workflow": [{"step": "x", "run": "s"}], "knowledge": agent_knowledge}))
    (bot / "subagents" / "s.md").write_text("---\nname: s\ndescription: d\nknowledge:\n  evidence: [Market Theories]\n---\nbody")
    concepts = tmp_path / "vault" / "10-Strategies" / "Concepts"
    concepts.mkdir(parents=True)
    (concepts / "VIX.md").write_text("---\ntags: [concept, volatility]\n---\n# VIX")
    (concepts / "Yield Curve.md").write_text("---\ntags: [concept, macro]\n---\n# YC")
    (tmp_path / "vault" / "10-Strategies" / "Market Theories.md").write_text("# MT")
    (tmp_path / "workflows").mkdir()
    return Registry.load(tmp_path)


def test_knowledge_parses_validates_and_flags_unread_notes(tmp_path):
    assert parse_knowledge(["A", "B"]) == {"method": ["A", "B"]} and parse_knowledge(None) == {}
    reg = _mini(tmp_path, {"context": ["Yield Curve"], "signal": ["VIX"], "method": ["Missing Note"]})
    issues = [str(i) for i in reg.validate()]
    assert any("knowledge use 'signal' unknown" in i for i in issues)  # there is no `signal` use: nothing has an edge yet
    assert any("[[Missing Note]] not found" in i for i in issues)
    reg = _mini(tmp_path / "ok", {"context": ["Yield Curve"]})
    warn = [i for i in reg.validate() if "market knowledge no agent reads" in i.message]
    assert [Path(i.where).stem for i in warn] == ["VIX"]  # read by nobody: a warning, so make check surfaces it


def test_tool_notes_reach_every_agent_with_that_tool(tmp_path):
    reg = _mini(tmp_path, {"context": ["Yield Curve"]}, tool_notes={"context": ["VIX"]})
    bot = reg.bots["b"]
    assert ("VIX", "context", "quant.vix") in reg.knowledge_of(bot)
    assert not [i for i in reg.validate() if i.level != "info"]  # every note read, every reference valid
    lines = "\n".join(claude_cli.knowledge_lines(reg, bot))
    assert "context, " + KNOWLEDGE_USES["context"] in lines and "VIX" in lines and "Yield Curve" in lines
    assert "Market Theories" in "\n".join(claude_cli.knowledge_lines(reg, bot.subagents["s"]))
    assert knowledge_family(reg.note_path("VIX")) == "Options · Volatility"
    assert knowledge_family(reg.note_path("Market Theories")) == "Evidence"


def test_the_real_framework_reads_all_its_market_knowledge():
    reg = Registry.load()
    bad = [i for i in reg.validate() if i.level == "error" or "market knowledge" in i.message]
    assert not bad, [str(i) for i in bad]
    users = reg.knowledge_users()
    # the D-067 rule travels: VIX reaches the bias reader as context, never as a reason to enter
    assert ("trade-planner.bias-reader", "context", "quant.vix") in users["vix"]
    assert len(users) >= 80


def test_canvas_draws_knowledge_families_and_the_brain_canvas():
    sys.path.insert(0, str(ROOT / "scripts"))
    import agent_canvas

    payload = agent_canvas.build_payload()
    brain = next(c for c in payload["canvases"] if c["id"] == "knowledge")
    fams = [n for n in brain["nodes"] if n["kind"] == "family"]
    assert fams and all(n["info"]["notes"] for n in fams)
    research = next(c for c in payload["canvases"] if c["id"] == "bot:research")
    assert any(n["kind"] == "knowledge" for n in research["nodes"])


def test_hook_asks_to_wire_a_new_note_and_stays_quiet_otherwise(tmp_path):
    hook = [sys.executable, str(ROOT / "scripts" / "knowledge_hook.py")]

    def run(path: Path) -> str:
        payload = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(path)}})
        return subprocess.run(hook, input=payload, capture_output=True, text=True, timeout=120, check=False).stdout

    assert run(ROOT / "src" / "edgewise" / "atlas.py") == ""  # not the vault
    note = ROOT / "vault" / "10-Strategies" / "Concepts" / "Zz Knowledge Hook Test.md"
    note.write_text("---\ntype: concept\ntags: [concept, macro]\n---\n# test\n", encoding="utf-8")
    try:
        out = json.loads(run(note))["hookSpecificOutput"]
        assert out["hookEventName"] == "PostToolUse" and "read by no agent" in out["additionalContext"]
    finally:
        note.unlink()
        subprocess.run([sys.executable, str(ROOT / "scripts" / "agent_map.py")], cwd=ROOT, capture_output=True, check=False)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "agent_canvas.py")], cwd=ROOT, capture_output=True, check=False)
