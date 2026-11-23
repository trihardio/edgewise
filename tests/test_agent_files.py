import shutil

import pytest
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.core import agent_files
from edgewise.core.agent_files import FileProblem, digest

REAL = agent_files.ROOT


@pytest.fixture
def root(tmp_path):
    """A copy of the framework, so saves never touch the real agents/."""
    for d in ("agents", "workflows"):
        shutil.copytree(REAL / d, tmp_path / d)
    (tmp_path / "config").mkdir()
    for f in ("tools.yaml", "settings.yaml"):
        shutil.copy(REAL / "config" / f, tmp_path / "config" / f)
    return tmp_path


def status(fn):
    with pytest.raises(FileProblem) as e:
        fn()
    return e.value.status


@pytest.mark.parametrize("rel", ["src/edgewise/cli.py", "agents/_schema/agent.schema.json", "agents/../.env",
                                 "config/risk.yaml", "workflows/sub/x.yaml", "agents/news/notes.txt"])
def test_only_map_files(root, rel):
    assert status(lambda: agent_files.read(rel, root)) in (403, 404)


def test_save_good_change_and_refuse_stale_or_breaking(root):
    rel = "agents/news/agent.yaml"
    f = agent_files.read(rel, root)
    good = f["text"].replace("model: haiku", "model: sonnet", 1)
    out = agent_files.save(rel, good, f["hash"], root, rebuild=False)
    assert out["hash"] == digest(good) and (root / rel).read_text() == good

    assert status(lambda: agent_files.save(rel, good + "\n# x", f["hash"], root, rebuild=False)) == 409  # old hash

    broken = good.replace("run: summarizer", "run: no-such-subagent")
    with pytest.raises(FileProblem) as e:
        agent_files.save(rel, broken, out["hash"], root, rebuild=False)
    assert e.value.status == 422 and any("no-such-subagent" in x for x in e.value.errors)
    assert (root / rel).read_text() == good  # rolled back

    assert status(lambda: agent_files.save(rel, "a: [unclosed", out["hash"], root, rebuild=False)) == 422
    assert status(lambda: agent_files.save(rel, "- just a list", out["hash"], root, rebuild=False)) == 422


def test_routes(monkeypatch, root):
    monkeypatch.setattr(agent_files.read, "__defaults__", (root,))  # the copy, not the real agents/
    monkeypatch.setattr(agent_files.save, "__defaults__", (root, False))
    c = TestClient(api.app)
    got = c.get("/api/agent-files", params={"path": "agents/research/subagents/chief-analyst.md"}).json()
    assert got["text"].startswith("---") and got["hash"] == digest(got["text"])
    assert c.get("/api/agent-files", params={"path": "src/edgewise/cli.py"}).status_code == 403
    bad = c.put("/api/agent-files", json={"path": "agents/news/agent.yaml", "text": "x: 1", "base_hash": "nope"})
    assert bad.status_code == 409 and "changed on disk" in bad.json()["detail"]
