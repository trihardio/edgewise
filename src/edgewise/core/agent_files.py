"""Read and save the files behind the workflow map (agents/**/*.yaml|md, workflows/*.yaml) from the Desk's editor.

A save is checked like `make check`: the file must parse, and the registry must not gain an error it did not have
before. A save that breaks the framework is rolled back and the errors are returned. A save against a file that
changed on disk since it was opened (another tab, an editor) is refused, so nobody's edit is lost silently. After a
good save the Agent Map note and the Agent Canvas are rebuilt (`make map`).
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

from edgewise.core.registry import Registry, split_frontmatter

ROOT = Path(__file__).resolve().parents[3]
MAX_BYTES = 200_000


class FileProblem(ValueError):
    def __init__(self, status: int, message: str, errors: list[str] | None = None) -> None:
        super().__init__(message)
        self.status, self.errors = status, errors or []


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def resolve(rel: str, root: Path = ROOT) -> Path:
    """Only map files: agents/<...>.yaml|.md and workflows/<id>.yaml, never anything else in the repo."""
    p = (root / rel).resolve()
    agents, workflows = (root / "agents").resolve(), (root / "workflows").resolve()
    ok = ((p.is_relative_to(agents) and p.suffix in (".yaml", ".md") and "_schema" not in p.parts)
          or (p.parent == workflows and p.suffix == ".yaml"))
    if not ok:
        raise FileProblem(403, f"{rel[:120]} is not a map file. Only agents/**/*.yaml, agents/**/*.md and "
                               "workflows/*.yaml can be edited here.")
    if not p.is_file():
        raise FileProblem(404, f"{rel[:120]} does not exist.")
    return p


def read(rel: str, root: Path = ROOT) -> dict[str, Any]:
    text = resolve(rel, root).read_text(encoding="utf-8")
    return {"path": rel, "text": text, "hash": digest(text)}


def _syntax(p: Path, text: str) -> None:
    try:
        if p.suffix == ".yaml":
            if not isinstance(yaml.safe_load(text), dict):
                raise FileProblem(422, "The YAML must be a mapping (key: value lines at the top level).")
        elif text.lstrip().startswith("---"):
            meta, _ = split_frontmatter(text)
            if not isinstance(meta, dict):
                raise FileProblem(422, "The frontmatter between the --- lines must be key: value lines.")
    except yaml.YAMLError as e:
        raise FileProblem(422, f"The file does not parse: {str(e)[:300]}") from e


def _errors(root: Path) -> set[str]:
    return {str(i) for i in Registry.load(root).validate() if i.level == "error"}


def save(rel: str, text: str, base_hash: str, root: Path = ROOT, rebuild: bool = True) -> dict[str, Any]:
    p = resolve(rel, root)
    if len(text.encode("utf-8")) > MAX_BYTES:
        raise FileProblem(413, f"The file is over {MAX_BYTES // 1000} KB.")
    old = p.read_text(encoding="utf-8")
    if digest(old) != base_hash:
        raise FileProblem(409, f"{rel} changed on disk after you opened it (another tab or editor). Reopen it to see "
                               "the new version, then make your edit again.")
    _syntax(p, text)
    before = _errors(root)
    p.write_text(text, encoding="utf-8")
    try:
        new = sorted(_errors(root) - before)
    except Exception as e:  # noqa: BLE001  the registry could not even load: same as an error
        new = [f"the registry could not load: {e}"]
    if new:
        p.write_text(old, encoding="utf-8")
        raise FileProblem(422, f"Not saved: the change adds {len(new)} error(s). The file is as it was.", new)
    warnings: list[str] = []
    if rebuild:
        for script in ("agent_map.py", "agent_canvas.py"):
            r = subprocess.run([sys.executable, str(root / "scripts" / script)], cwd=root, capture_output=True,
                               text=True, timeout=120, check=False)
            if r.returncode != 0:
                warnings.append(f"Saved, but scripts/{script} failed: {(r.stderr or r.stdout).strip()[-300:]}")
    return {"path": rel, "hash": digest(text), "warnings": warnings}
