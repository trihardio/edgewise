"""Brain Atlas: the app's knowledge as one graph, grouped into six regions like a brain atlas.

Nodes are things that exist in the repo, nothing generated: vault notes, Decision Log entries, bots, subagents,
workflows, tools, strategy YAMLs, DSL functions and news feeds. Edges are references that exist in the files:
- a note's [[wikilink]] to another note (by file name or alias; image embeds are skipped);
- a Decision Log entry's wikilinks, and the Decision Log note to each of its entries;
- a bot to its subagents, its tools, the bots it delegates to and the vault notes or folders it reads;
- a subagent to its tools; a workflow to the bots and subagents its steps call;
- a strategy YAML to the DSL functions its rules call, and a strategy note to its YAML (`yaml:` in the frontmatter);
- a concept note to the DSL function its `detector:` names;
- a news feed to the Data Sources note.
The graph is rebuilt only when a source file is added, removed, moved or edited (a digest of paths and mtimes), so a
request costs a stat walk.
"""

from __future__ import annotations

import contextlib
import hashlib
import re
import threading
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import yaml

from lemma.core.registry import ROOT, Registry, split_frontmatter, step_refs

# key, anatomical name, what lives there (the reference atlas's six regions, Lemma's contents)
REGIONS = (
    ("frontal", "Frontal", "Decisions · Roadmap"),
    ("parietal", "Parietal", "Concepts · Tools"),
    ("temporal", "Temporal", "Bots · Workflows"),
    ("occipital", "Occipital", "Markets · Sources"),
    ("cerebellum", "Cerebellum", "Backtests · Journal"),
    ("stem", "Brain stem", "Index · Routing"),
)
FRONTAL_NOTES = {"Roadmap", "Dev Board"}  # 00-System notes that are plans, not routing
FOLDER_REGION = {
    "90-Decisions": "frontal", "10-Strategies": "parietal", "20-Markets": "occipital", "30-Research": "occipital",
    "80-Data-Sources": "occipital", "40-Backtests": "cerebellum", "50-Journal": "cerebellum",
    "05-Inbox": "cerebellum", "60-Portfolio": "cerebellum", "00-System": "stem",
}
SKIP_DIRS = {".obsidian", ".trash", "_templates", "assets"}
WIKILINK = re.compile(r"(!?)\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
DECISION = re.compile(r"^## (D-\d{3}) · (.+?)\s*$", re.MULTILINE)
IDENT = re.compile(r"\b([a-z_][a-z0-9_]*)\s*\(")
LABEL = re.compile(r"\s+(?:v\d+|\([^)]*\))\s*$")  # a version or run label at the end of a strategy link

_lock = threading.Lock()
_cache: dict[str, Any] = {"sig": None, "graph": None}


class _Graph:
    def __init__(self) -> None:
        self.nodes: dict[str, dict[str, Any]] = {}
        self.edges: set[tuple[str, str]] = set()

    def node(self, nid: str, label: str, region: str, kind: str, path: str = "", sub: str = "") -> None:
        self.nodes.setdefault(nid, {"id": nid, "label": label, "region": region, "kind": kind,
                                    "path": path, "sub": " ".join(sub.split())[:140]})

    def edge(self, a: str, b: str) -> None:
        if a != b:
            self.edges.add((a, b) if a < b else (b, a))


def _notes(vault: Path) -> list[Path]:
    return sorted(p for p in vault.rglob("*.md") if not SKIP_DIRS.intersection(p.relative_to(vault).parts[:-1]))


def _region(rel: Path, meta: dict[str, Any]) -> str:
    if meta.get("type") == "moc" or len(rel.parts) == 1:  # maps of content and Home route, they hold no content
        return "stem"
    if rel.parts[0] == "00-System" and rel.stem in FRONTAL_NOTES:
        return "frontal"
    return FOLDER_REGION.get(rel.parts[0], "stem")


def _sources(root: Path) -> Iterable[Path]:
    yield from _notes(root / "vault")
    for pattern in ("agents/**/*.yaml", "agents/**/*.md", "workflows/*.yaml", "strategies/**/*.yaml"):
        yield from root.glob(pattern)
    yield from (root / "config" / "tools.yaml", root / "config" / "news.yaml",
                root / "src" / "lemma" / "strategies" / "expr.py")


def signature(root: Path = ROOT) -> tuple[str, float]:
    """(digest of every source path with its mtime, newest mtime). A move or rename changes the digest even when the
    file count and the newest mtime stay the same."""
    stats = []
    for p in _sources(root):
        with contextlib.suppress(OSError):  # not there, or deleted since the listing
            stats.append((p.as_posix(), p.stat().st_mtime_ns))
    digest = hashlib.blake2b(repr(sorted(stats)).encode(), digest_size=16).hexdigest()
    return digest, max((m for _, m in stats), default=0) / 1e9


def build(root: Path = ROOT) -> dict[str, Any]:
    g = _Graph()
    vault = root / "vault"

    # ── vault notes ──────────────────────────────────────────
    by_name: dict[str, str] = {}
    bodies: dict[str, str] = {}
    texts: dict[str, str] = {}
    metas: dict[str, dict[str, Any]] = {}
    for p in _notes(vault):
        rel = p.relative_to(vault)
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:  # deleted or renamed since the listing
            continue
        try:
            meta, body = split_frontmatter(text)
        except yaml.YAMLError:  # a broken frontmatter still leaves the note and its links on the map
            meta, body = {}, text
        meta = meta if isinstance(meta, dict) else {}
        nid = f"note:{rel.with_suffix('').as_posix()}"
        sub = " · ".join(str(meta[k]) for k in ("type", "status") if meta.get(k))
        g.node(nid, rel.stem, _region(rel, meta), "note", f"vault/{rel.as_posix()}", sub)
        bodies[nid], texts[nid], metas[nid] = body, text, meta
        by_name[rel.with_suffix("").as_posix().lower()] = nid  # [[folder/Note]] links
        by_name.setdefault(rel.stem.lower(), nid)
        aliases = meta.get("aliases")
        for alias in [aliases] if isinstance(aliases, str) else aliases if isinstance(aliases, list) else []:
            by_name.setdefault(str(alias).lower(), nid)

    def resolve(target: str) -> str | None:
        """A note by path, name or alias. Attachments never match: only notes are in `by_name`."""
        t = target.strip().removesuffix(".md").lower()
        return by_name.get(t) or by_name.get(t.rsplit("/", 1)[-1])

    unresolved: list[tuple[str, str]] = []  # tried again below against strategy YAML names

    def links(src: str, text: str) -> None:
        for bang, target in WIKILINK.findall(text):
            if bang:
                continue  # an embed (image, file, transclusion) is not a reference
            dst = resolve(target)
            if dst:
                g.edge(src, dst)
            else:
                unresolved.append((src, target.strip().lower()))

    log = next((n for n in bodies if n.endswith("/Decision Log")), None)
    for nid, text in texts.items():
        if nid != log:
            links(nid, text)  # frontmatter too: backtest reports name their strategy as strategy: "[[...]]"

    # ── Decision Log entries ─────────────────────────────────
    if log:
        text = bodies[log]
        heads = list(DECISION.finditer(text))
        links(log, text[: heads[0].start()] if heads else text)  # each entry's links go to the entry below
        for i, m in enumerate(heads):
            did = f"decision:{m.group(1)}"
            section = text[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            status = re.match(r"\s*\*\*(\w+)\*\*", section)
            g.node(did, f"{m.group(1)} · {m.group(2)}", "frontal", "decision", g.nodes[log]["path"],
                   status.group(1) if status else "")
            g.edge(log, did)
            links(did, section)

    # ── bots, subagents, workflows, tools ────────────────────
    reg = Registry.load(root)
    for t in reg.tools.values():
        g.node(f"tool:{t.id}", t.id, "parietal", "tool", "config/tools.yaml", f"{t.status} · {t.desc}")
    for b in reg.bots.values():
        bid = f"bot:{b.id}"
        g.node(bid, b.name, "temporal", "bot", b.path.relative_to(root).as_posix(), b.role)
        for t in b.tools:
            g.edge(bid, f"tool:{t}")
        for d in b.delegates_to:
            g.edge(bid, f"bot:{d}")
        for s in b.subagents.values():
            sid = f"subagent:{s.ref}"
            g.node(sid, s.ref, "temporal", "subagent", s.path.relative_to(root).as_posix(), s.description)
            g.edge(bid, sid)
            for t in s.tools:
                g.edge(sid, f"tool:{t}")
        for ref in b.borrowed:
            g.edge(bid, f"subagent:{ref}")
        for target in b.reads_vault:
            t = str(target).rstrip("/")
            for nid in bodies:
                if nid == f"note:{t.removesuffix('.md')}" or nid.startswith(f"note:{t}/"):
                    g.edge(bid, nid)
    # market knowledge: the notes each bot and subagent reads (`knowledge:`) and the notes that explain each tool
    def note_id(name: str) -> str | None:
        path = reg.note_path(name)
        nid = f"note:{path.relative_to(vault).with_suffix('').as_posix()}" if path else None
        return nid if nid in bodies else None

    for b in reg.bots.values():
        for agent, aid in [(b, f"bot:{b.id}"), *((s_, f"subagent:{s_.ref}") for s_ in b.subagents.values())]:
            for name, _, _ in reg.knowledge_of(agent):
                if (nid := note_id(name)) is not None:
                    g.edge(aid, nid)
    for t in reg.tools.values():
        for names in t.notes.values():
            for name in names:
                if (nid := note_id(name)) is not None:
                    g.edge(f"tool:{t.id}", nid)
    for w in reg.workflows.values():
        wid = f"workflow:{w.id}"
        g.node(wid, w.name, "temporal", "workflow", w.path.relative_to(root).as_posix(), w.description)
        for step in w.steps:
            for ref in step_refs(step):
                g.edge(wid, f"subagent:{ref}" if "." in ref else f"bot:{ref}")

    # ── DSL functions, strategy YAMLs ────────────────────────
    import pandas as pd

    from lemma.strategies.expr import build_functions
    blank = pd.DataFrame({c: [1.0] for c in ("open", "high", "low", "close", "volume")},
                         index=pd.DatetimeIndex(["2026-01-01"], tz="UTC"))
    fns = set(build_functions(blank))
    for f in sorted(fns):
        g.node(f"dsl:{f}", f"{f}()", "parietal", "dsl", "src/lemma/strategies/expr.py", "DSL function")
    for nid, meta in metas.items():
        det = str(meta.get("detector") or "")
        for f in set(re.findall(r"\w+", det)) & fns:
            g.edge(nid, f"dsl:{f}")
    yaml_ids: dict[str, str] = {}
    yaml_names: dict[str, str] = {}
    for p in sorted((root / "strategies").rglob("*.yaml")):
        if p.name.startswith("_"):
            continue
        rel = p.relative_to(root).as_posix()
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:  # deleted or renamed since the listing
            continue
        try:
            spec = yaml.safe_load(text) or {}
        except yaml.YAMLError:
            spec = {}
        yid = f"strategy:{rel}"
        yaml_ids[rel] = yid
        if isinstance(spec, dict) and spec.get("name"):
            yaml_names.setdefault(str(spec["name"]).strip().lower(), yid)
        g.node(yid, p.stem, "parietal", "strategy", rel, str(spec.get("name") or spec.get("description") or "")
               if isinstance(spec, dict) else "")
        for f in set(IDENT.findall(text)) & fns:
            g.edge(yid, f"dsl:{f}")
    for nid, meta in metas.items():
        y = (str(meta.get("yaml") or meta.get("code") or "").split() or [""])[0]
        if y in yaml_ids:
            g.edge(nid, yaml_ids[y])
    for src, target in unresolved:  # [[SMC SR Flip POI v2]] in a backtest report: no note, but a YAML of that name
        dst, base = yaml_names.get(target), target
        while dst is None and LABEL.search(base):  # [[X v2]] whose YAML was retired, [[X (round 6 F1)]]: the family
            base = LABEL.sub("", base)
            dst = resolve(base) or yaml_names.get(base)
        if dst:
            g.edge(src, dst)

    # ── news feeds ───────────────────────────────────────────
    sources_note = by_name.get("data sources")
    try:
        news = yaml.safe_load((root / "config" / "news.yaml").read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        news = {}
    groups = news.get("groups") if isinstance(news, dict) else None
    for gkey, group in (groups.items() if isinstance(groups, dict) else []):
        group = group if isinstance(group, dict) else {}
        feeds = group.get("feeds")
        for feed in feeds if isinstance(feeds, list) else []:
            name = str(feed.get("name") or feed.get("url") or "") if isinstance(feed, dict) else str(feed)
            if not name:
                continue
            fid = f"feed:{gkey}:{name}"
            g.node(fid, name, "occipital", "feed", "config/news.yaml", f"{group.get('name', gkey)} news")
            if sources_note:
                g.edge(fid, sources_note)

    # ── finish: drop edges to things that do not exist, count links ──
    edges = sorted((a, b) for a, b in g.edges if a in g.nodes and b in g.nodes)
    deg: dict[str, int] = dict.fromkeys(g.nodes, 0)
    for a, b in edges:
        deg[a] += 1
        deg[b] += 1
    order = sorted(g.nodes, key=lambda n: ([r[0] for r in REGIONS].index(g.nodes[n]["region"]), n))
    index = {n: i for i, n in enumerate(order)}
    nodes = [{**g.nodes[n], "links": deg[n]} for n in order]
    counts = {r[0]: 0 for r in REGIONS}
    for n in nodes:
        counts[n["region"]] += 1
    return {
        "regions": [{"key": k, "name": name, "sub": sub, "count": counts[k]} for k, name, sub in REGIONS],
        "nodes": nodes,
        "edges": [[index[a], index[b]] for a, b in edges],
    }


def atlas(root: Path = ROOT) -> dict[str, Any]:
    """The graph, rebuilt only when a source file changed since the last build."""
    sig = signature(root)
    with _lock:
        if _cache["sig"] == (root, sig):
            return _cache["graph"]
    graph = {**build(root), "built": round(sig[1])}
    with _lock:
        _cache.update(sig=(root, sig), graph=graph)
    return graph
