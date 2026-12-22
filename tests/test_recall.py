"""Project memory search: finds notes and chats, follows edits, keeps bot runs and keys out."""

import json
import os
from contextlib import closing

from edgewise.vault import recall


def _chat(path, entrypoint, prompt, reply):
    rows = [{"type": "user", "entrypoint": entrypoint, "timestamp": "2026-12-01T00:00:00Z", "message": {"content": prompt}},
            {"type": "assistant", "entrypoint": entrypoint, "message": {"content": [{"type": "text", "text": reply}]}}]
    path.write_text("\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + '\n{"type":"user","mess', encoding="utf-8")


def _project(tmp_path):
    root, claude = tmp_path / "repo", tmp_path / "claude"
    for d in ("vault/90-Decisions", "vault/00-System", "vault/10-Strategies/Strategies"):
        (root / d).mkdir(parents=True)
    (claude / "memory").mkdir(parents=True)
    (root / "vault/90-Decisions/Decision Log.md").write_text(
        "# Decision Log\n\n## D-001 · Python core\nBecause of pandas.\n\n## D-010 · Near-misses off\nThe bot lost 17R on them.\n",
        encoding="utf-8")
    (root / "vault/00-System/Handoff.md").write_text(
        "# Handoff\nintro\n\n## 2026-12-22 newest\nhalf done\n\n## 2026-12-21 older\nold\n", encoding="utf-8")
    (root / "vault/00-System/Dev Board.md").write_text(
        "## Doing\n- [ ] open card [[Notes/x|shown]]\n- [x] closed card\n", encoding="utf-8")
    (root / "vault/10-Strategies/Strategies/Flow.md").write_text("---\nstatus: forward-testing\n---\n", encoding="utf-8")
    _chat(claude / "a.jsonl", "claude-vscode", "why is gold red <system-reminder>hidden</system-reminder>",
          "The dollar rose. api_key=abcdef1234567890")
    _chat(claude / "b.jsonl", "sdk-cli", "gold bot run", "machine output")
    return root, claude


def test_finds_notes_and_chats_and_follows_edits(tmp_path):
    root, claude = _project(tmp_path)
    db = tmp_path / "r.db"
    with closing(recall.refresh(db, root, claude)) as con:
        top = recall.search(con, "why did the bot lose on near-misses?")[0]
        assert (top["kind"], top["line"]) == ("decision", 6)
        chats = recall.search(con, "gold", kind="chat")
        assert [h["path"] for h in chats] == ["chat:a"], "the app's own bot runs stay out"
        body = con.execute("SELECT body FROM parts WHERE path='chat:a'").fetchone()[0]
        assert "hidden" not in body and "abcdef1234567890" not in body and "The dollar rose" in body
        assert recall.search(con, 'odd "quotes" AND (') == []

    log = root / "vault/90-Decisions/Decision Log.md"
    log.write_text("## D-011 · Silver\nNew text about silver.\n", encoding="utf-8")
    os.utime(log, (1, 1))
    (claude / "a.jsonl").unlink()
    with closing(recall.refresh(db, root, claude)) as con:
        assert recall.search(con, "silver")[0]["head"].endswith("D-011 · Silver")
        assert not recall.search(con, "near-misses") and not recall.search(con, "gold")


def test_a_later_decision_outranks_the_one_it_overrules(tmp_path):
    root, claude = _project(tmp_path)
    (root / "vault/90-Decisions/Decision Log.md").write_text(
        "## D-020 · Swing limit plans stay on (2025-01-01)\nSwing limit plans allowed.\n\n"
        "## D-090 · Swing limit plans go off (2026-12-22)\nSwing limit plans refused.\n", encoding="utf-8")
    with closing(recall.refresh(tmp_path / "r.db", root, claude)) as con:
        assert [h["day"] for h in recall.search(con, "swing limit plans")] == ["2026-12-22", "2025-01-01"]


def test_decision_and_start_page(tmp_path):
    root, _ = _project(tmp_path)
    assert recall.decision("10", root) == "## D-010 · Near-misses off\nThe bot lost 17R on them."
    assert recall.decision("1", root).startswith("## D-001")
    assert recall.decision("99", root).startswith("no D-99")
    (root / "strategies").mkdir()
    (root / "strategies/a.yaml").write_text("name: Proven\nstatus: forward-testing\n", encoding="utf-8")
    (root / "strategies/b.yaml").write_text("name: Failed\nstatus: rejected\n", encoding="utf-8")
    page = recall.start_page(root)
    assert "half done" in page and "- 2026-12-21 older" in page and "\nold\n" not in page
    assert "- open card shown" in page and "closed card" not in page
    assert "**on paper now** (1): Proven" in page and "**rejected** (1)" in page and "): Flow" in page
    assert page.index("D-010") < page.index("D-001")
