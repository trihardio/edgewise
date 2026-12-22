from fastapi.testclient import TestClient

from edgewise.api.app import app
from edgewise.core import claude_cli
from edgewise.core.registry import Registry


def test_agent_map_matches_the_registry():
    r = TestClient(app).get("/api/agent-map")
    assert r.status_code == 200
    data = r.json()
    assert set(data) == {"generated_at", "root", "canvases", "avatars"}
    reg = Registry.load()
    by_id = {c["id"]: c for c in data["canvases"]}
    assert "overview" in by_id
    assert {f"bot:{b}" for b in reg.bots} <= set(by_id)
    workflows = [c for c in data["canvases"] if c["id"].startswith("workflow:")]
    assert len(workflows) == len(reg.workflows) == 7


def test_every_workflow_step_ref_resolves_and_is_drawn():
    data = TestClient(app).get("/api/agent-map").json()
    by_id = {c["id"]: c for c in data["canvases"]}
    reg = Registry.load()
    for wf in reg.workflows.values():
        canvas = by_id[f"workflow:{wf.id}"]
        drawn_steps = {n["info"].get("step") for n in canvas["nodes"]}
        node_ids = {n["id"] for n in canvas["nodes"]}
        assert all(e["from"] in node_ids and e["to"] in node_ids for e in canvas["edges"]), wf.id
        for step in wf.steps:
            refs = step.get("parallel") or ([step["run"]] if "run" in step else [])
            for ref in refs:
                assert reg.resolve(ref) is not None, f"{wf.id}: step {step['id']} → {ref}"
            if refs:
                assert step["id"] in drawn_steps, f"{wf.id}: step {step['id']} has no node"


def test_borrowed_subagents_resolve_and_run_under_their_owners_name():
    from edgewise.core.registry import Registry
    reg = Registry.load()
    news, research = reg.bots["news"], reg.bots["research"]
    assert news.sub("research.fundamentals") is research.subagents["fundamentals"]  # one definition, two users
    run = claude_cli.agents_json(reg, news)
    assert run["research-fundamentals"]["prompt"].endswith(research.subagents["fundamentals"].prompt)
    assert "research-fundamentals" not in claude_cli.agents_json(reg, news, borrowed=False)  # the export writes it once
    assert claude_cli.agents_json(reg, research)["research-chief-analyst"]["model"] == "claude-opus-5-6"
    assert "research.fundamentals → research-fundamentals" in claude_cli.system_prompt(reg, news)
    assert not [i for i in reg.validate() if i.level == "error"]


def test_unknown_borrowed_subagent_is_an_error():
    from edgewise.core.registry import Registry
    reg = Registry.load()
    reg.bots["news"].declared_subagents.append("research.nope")
    assert any("borrowed subagent 'research.nope'" in i.message for i in reg.validate())


def test_every_bot_runs_on_a_pinned_model():
    reg = Registry.load(claude_cli.ROOT)
    for bot in reg.bots.values():
        cmd, _, _ = claude_cli._command(reg, bot, "x", None, False)
        models = {cmd[cmd.index("--model") + 1]} | {s["model"] for s in claude_cli.agents_json(reg, bot).values()}
        assert models <= {"claude-opus-5-6", "claude-sonnet-5-6", "claude-haiku-5-5"}, bot.id
    assert claude_cli.model_label("sonnet") == "Sonnet 5.6"
