"""The company page's two sources are read at the same time; one failing leaves the other standing, with its reason."""
from datetime import UTC, datetime

from lemma.research import idx_company


def test_yahoo_failing_keeps_the_exchange_sections_and_says_why(monkeypatch):
    def down(t):
        raise ValueError(f"no statements for {t}")

    monkeypatch.setattr(idx_company, "_statements", down)
    monkeypatch.setattr(idx_company, "_get", lambda path, name, ttl: {})
    monkeypatch.setattr(idx_company, "company", lambda prof: {"about": "A bank"})
    monkeypatch.setattr(idx_company, "ownership", lambda prof, listed: {"holders": 1})
    monkeypatch.setattr(idx_company, "actions", lambda t, prof, today: {"rows": [], "at": today <= datetime.now(UTC)})
    out = idx_company.sections("BBRI", snap={})
    assert out["company"] == {"about": "A bank"} and out["ownership"] == {"holders": 1} and out["actions"]["at"]
    assert out["errors"] == ["Financials: ValueError: no statements for BBRI"]
