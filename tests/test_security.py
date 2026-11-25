"""Security guards (SECURITY.md): the local API serves localhost only and refuses foreign-origin writes;
bot runs can't start another paid run, install software or build the shared ui/dist."""
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.core import claude_cli

PLAN = {"symbol": "IDX:BBRI", "side": "long", "entry": 4000, "stop": 3900, "targets": [4300], "equity": 100_000_000}


def test_dns_rebinding_host_is_refused():
    c = TestClient(api.app)
    assert c.get("/api/meta").status_code == 200
    assert c.get("/api/meta", headers={"host": "evil.example"}).status_code == 400
    assert c.get("/api/meta", headers={"host": "localhost:5173"}).status_code == 200  # the Vite proxy


def test_foreign_origin_write_is_refused():
    c = TestClient(api.app)
    assert c.post("/api/plan", json=PLAN, headers={"origin": "https://evil.example"}).status_code == 403
    assert c.post("/api/plan", json=PLAN, headers={"origin": "http://127.0.0.1:5173"}).status_code == 200
    assert c.post("/api/plan", json=PLAN).status_code == 200  # no Origin: curl, the desktop app, tests


def test_bot_runs_deny_nested_paid_runs_and_installs():
    cmd = " ".join(claude_cli.DENIED)
    for needle in ("edgewise agent", "make agent", "make setup", "make ui-build", "make run-all"):
        assert needle in cmd
    i = next(i for i, x in enumerate(_cmd()) if x == "--disallowedTools")
    assert _cmd()[i + 1] == ",".join(claude_cli.DENIED)



def _cmd():
    from edgewise.core.registry import Registry
    reg = Registry.load()
    return claude_cli._command(reg, reg.bots["screener"], "x", None, False)[0]


def test_strategy_editor_cannot_write_outside_strategies():
    """PUT /api/strategies/source writes files: every path that leaves strategies/ or names a template is refused."""
    c = TestClient(api.app)
    for bad in ("../config/risk.yaml", "/etc/hosts", "strategies/../config/risk.yaml", "strategies/_template.yaml",
                "strategies/nope.yaml", "config/risk.yaml"):
        assert c.put("/api/strategies/source", json={"spec": bad, "text": "name: x\n"}).status_code == 400, bad
