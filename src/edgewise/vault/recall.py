"""Project memory without reading it all: full-text search over every note, research file and past chat, plus a short
generated start page. Local SQLite only, no AI. The index holds chat text, so it stays in data/cache (git-ignored)."""

from __future__ import annotations

import json
import re
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
DB = ROOT / "data" / "cache" / "recall.db"
START = ROOT / "vault" / "00-System" / "Start Here.md"
CLAUDE_DIR = Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
NOTES = ("*.md", "vault/**/*.md", "docs/**/*.md", "agents/**/*.md", "ui/*.md", "desktop/*.md", "scripts/research/**/*.md",
         "strategies/**/*.yaml", "config/*.yaml")
CHUNK = 1800
VERSION = 2  # bump when parsing changes, so old indexes rebuild
# bm25 is negative (lower is better), so a weight above 1 lifts a source
WEIGHT = {"decision": 1.5, "memory": 1.4, "research": 1.2, "note": 1.1, "chat": 0.8, "config": 0.8, "backtest": 0.6}
_DATE = re.compile(r"20\d\d-[01]\d-[0-3]\d")
_SECRET = re.compile(r"\b(?:sk|pk|ghp|gho|github_pat|xox[bap]|AKIA|AIza)[-_A-Za-z0-9]{16,}"
                     r"|(?i:\b(?:api[_-]?key|secret|token|password)\s*[=:]\s*)[^\s\"']{8,}")
_TAGGED = re.compile(r"<(system-reminder|ide_\w+|task-notification|command-\w+|local-command-\w+)\b.*?</\1>", re.DOTALL)
_STOP = frozenset(["a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "can", "did", "do", "does", "for", "from", "had", "has", "have", "how", "i", "in", "is", "it", "its", "me", "my", "of", "on", "or", "our", "so", "than", "that", "the", "their", "them", "then", "there", "these", "they", "this", "to", "was", "we", "were", "what", "when", "where", "which", "who", "why", "will", "with", "you", "your"])


def _kind(path: str) -> str:
    for part, kind in (("Decision Log", "decision"), ("/memory/", "memory"), ("40-Backtests", "backtest"),
                       ("30-Research", "research"), ("scripts/research", "research"), (".yaml", "config")):
        if part in path:
            return kind
    return "note"


def _split(text: str) -> list[tuple[int, str, str]]:
    """(line, heading, text) for each section of a note; long sections are cut at line ends."""
    out: list[tuple[int, str, str]] = []
    head, start, buf, size, fence = "", 1, [], 0, False

    def flush() -> None:
        if any(x.strip() for x in buf):
            out.append((start, head, "\n".join(buf)))

    for n, line in enumerate(text.splitlines(), 1):
        fence ^= line.startswith("```")
        title = not fence and re.match(r"#{1,4} +(.*)", line)
        if title or size > CHUNK:
            flush()
            start, buf, size = n, [], 0
        if title:
            head = title[1].strip()
        buf.append(line)
        size += len(line) + 1
    flush()
    return out


def _turns(path: Path) -> list[tuple[int, str, str]]:
    """(line, date, text) for each prompt of a chat with the replies to it. The app's own bot runs are skipped."""
    out: list[tuple[int, str, str]] = []
    line_no, date, buf = 0, "", []

    def flush() -> None:
        whole = "\n".join(buf)
        for i in range(0, len(whole), CHUNK * 2):
            out.append((line_no, date, whole[i:i + CHUNK * 2]))

    with path.open(encoding="utf-8", errors="replace") as f:
        for n, raw in enumerate(f, 1):
            if '"type":"user"' not in raw and '"type":"assistant"' not in raw:
                continue
            try:
                row = json.loads(raw)
            except ValueError:  # the last line of a chat still being written
                continue
            if row.get("entrypoint") == "sdk-cli":
                return []
            if row.get("isMeta") or row.get("isSidechain") or row.get("type") not in ("user", "assistant"):
                continue
            body = (row.get("message") or {}).get("content") or ""
            if isinstance(body, list):
                body = "\n".join(x.get("text", "") for x in body if x.get("type") == "text")
            body = _TAGGED.sub("", body).strip()
            if not body:
                continue
            if row["type"] == "user":
                flush()
                line_no, date, buf = n, row.get("timestamp", "")[:10], [f"Rassam: {body}"]
            else:
                buf.append(f"Claude: {body}")
    flush()
    return out


def refresh(db: Path = DB, root: Path = ROOT, claude: Path = CLAUDE_DIR) -> sqlite3.Connection:
    """Open the index and re-read only the files that changed since the last call."""
    db.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db, timeout=60)
    if con.execute("PRAGMA user_version").fetchone()[0] != VERSION:
        con.executescript(f"""DROP TABLE IF EXISTS files; DROP TABLE IF EXISTS parts;
            CREATE TABLE files(path TEXT PRIMARY KEY, stamp TEXT);
            CREATE VIRTUAL TABLE parts USING fts5(head, body, path UNINDEXED, line UNINDEXED, kind UNINDEXED, day UNINDEXED,
                                                  tokenize='porter unicode61');
            PRAGMA user_version={VERSION};""")
    now: dict[str, Path] = {p.relative_to(root).as_posix(): p for g in NOTES for p in root.glob(g) if p.is_file()}
    now.pop("vault/00-System/Start Here.md", None)  # generated from the others
    now |= {f"~/memory/{p.name}": p for p in claude.glob("memory/*.md")}
    now |= {f"chat:{p.stem}": p for p in claude.glob("*.jsonl")}
    old = dict(con.execute("SELECT path, stamp FROM files"))
    with con:
        for gone in old.keys() - now.keys():
            con.execute("DELETE FROM parts WHERE path=?", (gone,))
            con.execute("DELETE FROM files WHERE path=?", (gone,))
        for key, p in now.items():
            try:
                st = p.stat()
                stamp = f"{st.st_mtime_ns}:{st.st_size}"
                if old.get(key) == stamp:
                    continue
                chat = key.startswith("chat:")
                rows = _turns(p) if chat else _split(p.read_text(encoding="utf-8", errors="replace"))
            except OSError:  # another tab moved it between the listing and the read
                continue
            kind = "chat" if chat else _kind("/" + key)
            title = "" if chat else p.stem + " · "
            edited = datetime.fromtimestamp(st.st_mtime, UTC).date().isoformat()
            con.execute("DELETE FROM parts WHERE path=?", (key,))
            con.executemany("INSERT INTO parts(head, body, path, line, kind, day) VALUES(?,?,?,?,?,?)",
                            [(title + h, _SECRET.sub("[secret]", b), key, n, kind,
                              m[0] if (m := _DATE.search(h) or _DATE.search(p.stem)) else edited) for n, h, b in rows])
            con.execute("INSERT OR REPLACE INTO files VALUES(?,?)", (key, stamp))
    return con


def search(con: sqlite3.Connection, query: str, limit: int = 6, kind: str | None = None) -> list[dict]:
    """Best sections first, at most two from one file. Any word may match: requiring all of them put old entries first."""
    words = [w for w in re.findall(r"[\w][\w.\-/%]*", query) if w.lower() not in _STOP] or query.split()
    quoted = ['"' + w.replace('"', "") + '"' for w in words]
    rank = "bm25(parts, 4.0, 1.0) * CASE kind " + " ".join(f"WHEN '{k}' THEN {v}" for k, v in WEIGHT.items()) + " END"
    # a later entry often overrules an earlier one, so 60 days of age halves a score
    rank += " / (1 + max(0, julianday('now') - coalesce(julianday(day), 0)) / 60.0)"
    hits: list[dict] = []
    per: dict[str, int] = {}
    for rid, head, path, line, k, day, snip in con.execute(
            f"SELECT rowid, head, path, line, kind, day, snippet(parts, 1, '', '', ' … ', 40) FROM parts "
            f"WHERE parts MATCH ? AND (? IS NULL OR kind = ?) ORDER BY {rank} LIMIT 200",
            (" OR ".join(quoted), kind, kind)) if quoted else ():
        if per.get(path, 0) >= 2:
            continue
        per[path] = per.get(path, 0) + 1
        hits.append({"id": rid, "head": head, "path": path, "line": line, "kind": k, "day": day, "text": " ".join(snip.split())})
        if len(hits) >= limit:
            break
    return hits


def decision(number: str, root: Path = ROOT) -> str:
    """One Decision Log entry in full."""
    log = (root / "vault/90-Decisions/Decision Log.md").read_text(encoding="utf-8")
    m = re.search(rf"^## D-0*{int(number)}\b.*?(?=^## D-|\Z)", log, re.MULTILINE | re.DOTALL)
    return m[0].strip() if m else f"no D-{number} in the Decision Log"


def _cut(text: str, n: int) -> str:
    text = " ".join(re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", text).replace("**", "").split())
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + " …"


def start_page(root: Path = ROOT) -> str:
    """The page a new chat reads: last handoff, open work, strategies on test, every decision in one line."""
    def read(p: str) -> str:
        f = root / p
        return f.read_text(encoding="utf-8") if f.exists() else ""

    hands = re.findall(r"^## .*?(?=^## |\Z)", read("vault/00-System/Handoff.md"), re.MULTILINE | re.DOTALL)
    board = read("vault/00-System/Dev Board.md")
    cards = []
    for col in ("Doing", "Next", "Inbox"):
        sec = re.search(rf"^## {col}\n(.*?)(?=^## |\Z)", board, re.MULTILINE | re.DOTALL)
        todo = re.findall(r"^- \[ \] (.*)", sec[1], re.MULTILINE) if sec else []
        cards += [f"**{col}** ({len(todo)} open)"] + [f"- {_cut(t, 110)}" for t in todo[:8]]
    from edgewise.forwardtest.bot import proven  # its rule, so the list cannot disagree

    status: dict[str, list[str]] = {}
    for p in sorted((root / "strategies").glob("[!_]*.yaml")):
        spec = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        on = proven(p.relative_to(root).as_posix(), root)
        status.setdefault("on paper now" if on else str(spec.get("status")), []).append(spec.get("name") or p.stem)
    books = [p.stem for p in sorted((root / "vault/10-Strategies/Strategies").glob("*.md"))
             if re.search(r"^status: *(?:forward-testing|live)\b", p.read_text(encoding="utf-8")[:600], re.MULTILINE)]
    decisions = re.findall(r"^## (D-\d+) · (.*)", read("vault/90-Decisions/Decision Log.md"), re.MULTILINE)
    return "\n".join([
        "---", "type: system", "tags: [system, generated]", f"updated: {datetime.now().astimezone():%Y-%m-%d}", "source: claude", "---",
        "# Start Here", "",
        "Generated by `make memory`; do not edit. A map of the whole project for a new chat. It holds titles, not findings:",
        "look a thing up before relying on it or repeating it. When two entries disagree, the later one holds.", "",
        "- `python -m edgewise recall \"words\"` searches every note, backtest, research file, memory and past chat.",
        "- `python -m edgewise recall D-206` prints one decision in full; `--show ID` prints one search hit in full.",
        "- Run it with `PYTHONPATH=src .venv/bin/python` from the repo folder.", "",
        "# Last handoff", "", (hands[0].strip() if hands else "None yet."), "",
        *(["**Earlier handoffs, in `vault/00-System/Handoff.md`; read the one your task continues:**",
           *[f"- {_cut(h.splitlines()[0][3:], 110)}" for h in hands[1:]], ""] if hands[1:] else []),
        "# Open work (Dev Board)", "", *cards, "",
        "# Strategies by status", "",
        *[f"- **{s}** ({len(n)})" + (": " + ", ".join(n) if s == "on paper now" else "") for s, n in sorted(status.items())],
        f"- **notes marked forward-testing or live** ({len(books)}): " + ", ".join(books), "",
        f"# Every decision, newest first ({len(decisions)})", "",
        *[f"- {i} {_cut(re.sub(r' *[(][^()]*20[0-9-]{8}[^()]*[)]$', '', t), 90 if n < 60 else 60)}"
          for n, (i, t) in enumerate(reversed(decisions))], ""])
