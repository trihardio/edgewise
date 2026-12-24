import os
from pathlib import Path

from lemma import atlas


def _w(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _repo(root: Path) -> None:
    _w(root, "config/settings.yaml", "agents: {default_model: sonnet}\n")
    _w(root, "config/tools.yaml", "vault.read: {desc: Read a note, status: ready}\nta.rsi: {desc: RSI}\n")
    _w(root, "config/news.yaml", "groups:\n  crypto:\n    name: Crypto\n    feeds:\n      - {name: CoinDesk, url: x}\n")
    _w(root, "agents/research/agent.yaml",
       "id: research\nname: Research Analyst\nrole: Researches\ntools: [vault.read]\nsubagents: [technicals]\n"
       "reads_vault: [20-Markets/]\n")
    _w(root, "agents/research/subagents/technicals.md",
       "---\nname: technicals\ndescription: Charts\ntools: [ta.rsi]\n---\nPrompt\n")
    _w(root, "workflows/daily.yaml", "id: daily\nname: Daily\nsteps:\n  - {id: a, parallel: [research, research.technicals]}\n")
    _w(root, "strategies/rsi-dip.yaml", "name: RSI dip\nentry: rsi(close, 14) < 30\n")
    _w(root, "strategies/_template.yaml", "name: template\nentry: rsi(close, 14)\n")
    _w(root, "src/lemma/strategies/expr.py", "# stand-in so the signature has the file\n")
    _w(root, "vault/Home.md", "# Home\n[[Volume Profile]] · [[Decision Log]]\n")
    _w(root, "vault/00-System/Roadmap.md", "# Roadmap\n[[Home]]\n")
    _w(root, "vault/10-Strategies/Quant.md", "---\ntype: moc\n---\n[[RSI]]\n")
    _w(root, "vault/10-Strategies/Concepts/RSI.md",
       "---\ntype: concept\naliases: ['Relative Strength Index']\ndetector: 'lemma.ta.indicators:rsi'\n---\n"
       "See [[VP]] and ![[assets/rsi.png]]\n")
    _w(root, "vault/10-Strategies/Concepts/Volume Profile.md", "---\naliases: [VP]\n---\nText\n")
    _w(root, "vault/10-Strategies/Strategies/RSI Dip.md", "---\nyaml: strategies/rsi-dip.yaml\n---\n[[Relative Strength Index]]\n")
    _w(root, "vault/10-Strategies/Concepts/Broken.md", "---\ndetector: a: b (c: d)\n---\n[[RSI]]\n")
    _w(root, "vault/20-Markets/Crypto.md", "# Crypto\n")
    _w(root, "vault/40-Backtests/2026-11-24 RSI Dip.md", "[[RSI Dip]] [[Missing note]]\n")
    _w(root, "vault/80-Data-Sources/Data Sources.md", "# Sources\n")
    _w(root, "vault/90-Decisions/Decision Log.md",
       "# Decision Log\n\n## D-001 · First (2026-11-20)\n**accepted** · [[Roadmap]]\n\n"
       "## D-002 · Second (2026-11-21)\n**proposed** · [[RSI]]\n")
    _w(root, "vault/_templates/Concept.md", "---\ntype: <% tp.x %>: y\n---\n")


def _ids(g: dict) -> tuple[dict[str, dict], set[tuple[str, str]]]:
    nodes = {n["id"]: n for n in g["nodes"]}
    ids = [n["id"] for n in g["nodes"]]
    return nodes, {tuple(sorted((ids[a], ids[b]))) for a, b in g["edges"]}


def test_atlas_maps_files_and_their_references(tmp_path):
    _repo(tmp_path)
    g = atlas.build(tmp_path)
    nodes, edges = _ids(g)
    has = lambda a, b: tuple(sorted((a, b))) in edges

    assert "note:_templates/Concept" not in nodes and "strategy:strategies/_template.yaml" not in nodes
    region = {k: n["region"] for k, n in nodes.items()}
    assert region["note:Home"] == "stem" and region["note:10-Strategies/Quant"] == "stem"  # index and map of content
    assert region["note:00-System/Roadmap"] == "frontal" and region["decision:D-002"] == "frontal"
    assert region["note:40-Backtests/2026-11-24 RSI Dip"] == "cerebellum" and region["bot:research"] == "temporal"
    assert region["feed:crypto:CoinDesk"] == "occipital" and region["dsl:rsi"] == "parietal"

    assert has("note:10-Strategies/Concepts/RSI", "note:10-Strategies/Concepts/Volume Profile")  # alias [[VP]]
    assert has("note:10-Strategies/Strategies/RSI Dip", "note:10-Strategies/Concepts/RSI")  # alias with spaces
    assert has("note:10-Strategies/Concepts/Broken", "note:10-Strategies/Concepts/RSI")  # broken frontmatter kept
    assert has("note:90-Decisions/Decision Log", "decision:D-001") and has("decision:D-001", "note:00-System/Roadmap")
    assert nodes["decision:D-002"]["sub"] == "proposed" and nodes["decision:D-001"]["label"] == "D-001 · First (2026-11-20)"
    assert has("bot:research", "subagent:research.technicals") and has("subagent:research.technicals", "tool:ta.rsi")
    assert has("bot:research", "tool:vault.read") and has("bot:research", "note:20-Markets/Crypto")
    assert has("workflow:daily", "subagent:research.technicals")
    assert has("strategy:strategies/rsi-dip.yaml", "dsl:rsi") and has("note:10-Strategies/Concepts/RSI", "dsl:rsi")
    assert has("note:10-Strategies/Strategies/RSI Dip", "strategy:strategies/rsi-dip.yaml")
    assert has("feed:crypto:CoinDesk", "note:80-Data-Sources/Data Sources")

    assert all(0 <= a < len(g["nodes"]) and 0 <= b < len(g["nodes"]) and a != b for a, b in g["edges"])
    assert not any("assets/rsi.png" in n["id"] for n in g["nodes"])  # an image embed is not a note
    deg = sum(n["links"] for n in g["nodes"])
    assert deg == 2 * len(g["edges"])
    assert {r["key"]: r["count"] for r in g["regions"]}["frontal"] == sum(n["region"] == "frontal" for n in g["nodes"])


def test_atlas_rebuilds_only_when_a_source_changes(tmp_path):
    _repo(tmp_path)
    first = atlas.atlas(tmp_path)
    assert atlas.atlas(tmp_path) is first
    p = tmp_path / "vault/20-Markets/Crypto.md"
    p.write_text("# Crypto\n[[Home]]\n", encoding="utf-8")
    os.utime(p, (p.stat().st_atime, p.stat().st_mtime + 5))
    second = atlas.atlas(tmp_path)
    assert second is not first and len(second["edges"]) == len(first["edges"]) + 1


def test_atlas_review_cases(tmp_path):
    """Cases a review found: frontmatter links, `code:` strategy notes, detectors without a module prefix, a dot in a
    note name, the Decision Log keeping only its own links, odd aliases and news.yaml, and a rename."""
    _repo(tmp_path)
    _w(tmp_path, "vault/40-Backtests/2026-11-25 Dip.md", '---\nstrategy: "[[RSI Dip]]"\n---\nNo body links\n')
    _w(tmp_path, "vault/10-Strategies/Strategies/RSI Dip.md", "---\ncode: strategies/rsi-dip.yaml  # rules\n---\nx\n")
    _w(tmp_path, "vault/10-Strategies/Concepts/Mean Reversion.md", "---\ndetector: 'rsi, crosses (DSL)'\naliases: MR\n---\n[[Fib 0.75 Area]]\n")
    _w(tmp_path, "vault/10-Strategies/Concepts/Fib 0.75 Area.md", "---\naliases: 5\n---\n[[MR]]\n")
    _w(tmp_path, "config/news.yaml", "groups: [not, a, mapping]\n")
    nodes, edges = _ids(atlas.build(tmp_path))
    has = lambda a, b: tuple(sorted((a, b))) in edges
    assert has("note:40-Backtests/2026-11-25 Dip", "note:10-Strategies/Strategies/RSI Dip")
    assert has("note:10-Strategies/Strategies/RSI Dip", "strategy:strategies/rsi-dip.yaml")
    assert has("note:10-Strategies/Concepts/Mean Reversion", "dsl:rsi")
    assert has("note:10-Strategies/Concepts/Mean Reversion", "note:10-Strategies/Concepts/Fib 0.75 Area")
    assert not any(k.startswith("feed:") for k in nodes)
    log = "note:90-Decisions/Decision Log"
    assert not has(log, "note:00-System/Roadmap") and has("decision:D-001", "note:00-System/Roadmap")

    first = atlas.signature(tmp_path)
    src, dst = tmp_path / "vault/20-Markets/Crypto.md", tmp_path / "vault/30-Research/Crypto.md"
    dst.parent.mkdir(parents=True, exist_ok=True)
    src.rename(dst)
    assert atlas.signature(tmp_path)[0] != first[0]  # a move changes the digest though count and newest mtime may not


def test_a_link_with_no_note_falls_back_to_a_strategy_yaml_of_that_name(tmp_path):
    _repo(tmp_path)
    _w(tmp_path, "vault/40-Backtests/2026-11-25 v2.md", '---\nstrategy: "[[RSI Dip v2]]"\n---\n![[RSI Dip v2]]\n')
    _w(tmp_path, "strategies/rsi-dip-v2.yaml", "name: RSI Dip v2\nentry: rsi(close, 14) < 25\n")
    nodes, edges = _ids(atlas.build(tmp_path))
    assert tuple(sorted(("note:40-Backtests/2026-11-25 v2", "strategy:strategies/rsi-dip-v2.yaml"))) in edges
    assert nodes["note:40-Backtests/2026-11-25 v2"]["links"] == 1  # the embed added nothing


def test_a_retired_version_or_labelled_run_links_to_its_strategy_family(tmp_path):
    """Reports keep `strategy: [[X v2]]` after the v2 YAML is retired; the family note is the real link left."""
    _repo(tmp_path)
    _w(tmp_path, "vault/40-Backtests/old.md", '---\nstrategy: "[[RSI Dip v3]]"\n---\n')
    _w(tmp_path, "vault/40-Backtests/run.md", '---\nstrategy: "[[RSI Dip v4 (round 6 F1)]]"\n---\n')
    _w(tmp_path, "vault/40-Backtests/gone.md", '---\nstrategy: "[[Nothing v2]]"\n---\n')
    nodes, edges = _ids(atlas.build(tmp_path))
    fam = "note:10-Strategies/Strategies/RSI Dip"
    assert tuple(sorted(("note:40-Backtests/old", fam))) in edges
    assert tuple(sorted(("note:40-Backtests/run", fam))) in edges
    assert nodes["note:40-Backtests/gone"]["links"] == 0  # no family either: it stays loose, which is the truth


def test_a_file_deleted_while_the_graph_is_built_is_left_out(tmp_path, monkeypatch):
    _repo(tmp_path)
    read = Path.read_text

    def gone(self, *a, **k):
        if self.name in ("rsi-dip.yaml", "Crypto.md"):
            raise FileNotFoundError(self)
        return read(self, *a, **k)

    monkeypatch.setattr(Path, "read_text", gone)
    labels = {n["path"] for n in atlas.build(tmp_path)["nodes"]}
    assert "strategies/rsi-dip.yaml" not in labels and "vault/Home.md" in labels
