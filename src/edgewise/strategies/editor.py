"""Edit a strategy file from the app: rename it, or change any of its YAML.

A save is checked before it touches the file: the YAML must parse, load as a strategy, and every rule must evaluate on
synthetic bars (offline, like `make validate` without the network). The name must stay unique, because saved tests are
grouped by name. The old text is copied to data/cache/strategy-backups/ first, then the new text replaces the file in
one step, so a failed save never leaves half a file. The file path never changes: saved results point at it.
"""

from __future__ import annotations

import json
import re
import shutil
import time
import uuid
from pathlib import Path
from typing import Any

import yaml

from edgewise.strategies.spec import ROOT, load_spec, validate

BACKUPS = ROOT / "data" / "cache" / "strategy-backups"
TRASH = ROOT / "data" / "cache" / "strategy-trash"
MAX_BYTES = 200_000


class EditError(ValueError):
    """A save that was refused; `problems` lists why, in plain words."""

    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def _names(skip: Path | None = None) -> dict[str, Path]:
    out = {}
    for p in (ROOT / "strategies").rglob("*.yaml"):
        if p.name.startswith("_") or (skip is not None and p.resolve() == skip.resolve()):
            continue
        try:
            n = (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("name")
        except (yaml.YAMLError, OSError, AttributeError):
            continue
        if n:
            out[str(n).strip().lower()] = p
    return out


def check(path: Path, text: str) -> list[str]:
    """Why `text` cannot replace `path`, or [] when it can."""
    if len(text.encode()) > MAX_BYTES:
        return [f"The file is over {MAX_BYTES // 1000} kB."]
    try:
        raw = yaml.safe_load(text)
    except yaml.YAMLError as e:
        return [f"YAML does not parse: {str(e).splitlines()[0]}"]
    if not isinstance(raw, dict) or not str(raw.get("name") or "").strip():
        return ["The file needs a top-level `name:`."]
    other = _names(path).get(str(raw["name"]).strip().lower())
    if other is not None:
        return [f"Another strategy is already named \"{raw['name']}\" ({other.relative_to(ROOT).as_posix()})."]
    tmp = path.with_name(f"_edit-{uuid.uuid4().hex[:8]}.yaml")  # "_" keeps it out of every strategy list meanwhile
    try:
        tmp.write_text(text, encoding="utf-8")
        spec = load_spec(tmp)
        from edgewise.data.market import load_ohlcv

        df = load_ohlcv("SYNTH:demo", spec.timeframe or "1h")
        return validate(spec, df)
    except Exception as e:  # noqa: BLE001 (any loader or rule error is a reason to refuse, said plainly)
        return [f"{type(e).__name__}: {str(e)[:300]}"]
    finally:
        tmp.unlink(missing_ok=True)


def save(path: Path, text: str) -> dict[str, Any]:
    """Check, back up the old file, then replace it. Raises EditError with the reasons when the text is refused."""
    problems = check(path, text)
    if problems:
        raise EditError(problems)
    BACKUPS.mkdir(parents=True, exist_ok=True)
    backup = BACKUPS / f"{path.stem}-{time.strftime('%Y%m%d-%H%M%S')}.yaml"
    backup.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
    tmp = path.with_name(f"_save-{uuid.uuid4().hex[:8]}.yaml")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
    return {"spec": path.relative_to(ROOT).as_posix(), "name": str(yaml.safe_load(text)["name"]).strip(),
            "backup": backup.relative_to(ROOT).as_posix()}


def rename_text(text: str, name: str) -> str:
    """`text` with its top-level `name:` line set to `name` (comments and layout kept)."""
    line = f"name: {yaml.safe_dump(name.strip(), default_style=None).strip().splitlines()[0]}"
    new, n = re.subn(r"(?m)^name:.*$", line, text, count=1)
    return new if n else f"{line}\n{text}"


def _index() -> list[dict[str, Any]]:
    """The archive's records ({spec, file, name, targets}), oldest first. The first format (2026-11-25) listed paths only:
    such an entry is read as the newest trash file named after it."""
    try:
        raw = json.loads((TRASH / "deleted.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out = []
    for e in raw if isinstance(raw, list) else []:
        if isinstance(e, str):
            stem = Path(e).stem
            files = sorted(f.name for f in TRASH.glob(f"{stem}-*.yaml")
                           if re.fullmatch(rf"{re.escape(stem)}-\d{{8}}-\d{{6}}\.yaml", f.name))
            e = {"spec": e, "file": files[-1] if files else None}
        if isinstance(e, dict) and isinstance(e.get("spec"), str):
            out.append(e)
    return out


def _write_index(entries: list[dict[str, Any]]) -> None:
    TRASH.mkdir(parents=True, exist_ok=True)
    (TRASH / "deleted.json").write_text(json.dumps(entries, indent=1), encoding="utf-8")


def deleted_specs() -> set[str]:
    """Strategy paths deleted from the app whose file is still missing (a restored file is not hidden)."""
    return {e["spec"] for e in _index() if not (ROOT / e["spec"]).is_file()}


def _name_of(path: Path) -> str:
    try:
        return str((yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("name") or path.stem).strip()
    except (OSError, yaml.YAMLError, AttributeError):
        return path.stem


def _blocked(spec: str, name: str, names: dict[str, Path] | None = None) -> list[str]:
    """Why this archived strategy cannot go back to its place now, or []. `names`: `_names()` read once by the caller."""
    dest = (ROOT / spec).resolve()
    if not dest.is_relative_to((ROOT / "strategies").resolve()):
        return [f"{spec[:80]} is not inside strategies/."]
    if dest.exists():
        return [f"{spec} exists again: a newer file took its place. Rename or delete that one first."]
    other = (_names(dest) if names is None else names).get(name.lower())  # dest does not exist here, so skipping it is moot
    if other is not None:
        return [f"Another strategy is now named \"{name}\" ({other.relative_to(ROOT).as_posix()}). Rename it first."]
    return []


def archive() -> list[dict[str, Any]]:
    """Deleted strategies still in the trash, newest first, each with `blocked`: why a restore would be refused now."""
    rows = []
    names = _names()  # once: per archived file it re-read every strategy, 7.8 s for 83 files (2026-12-05)
    for e in _index():
        f = TRASH / e["file"] if e.get("file") else None
        if f is None or not f.is_file():
            continue
        name = _name_of(f)
        try:
            deleted_at = int(time.mktime(time.strptime(f.stem[-15:], "%Y%m%d-%H%M%S")))  # the name carries the local time
        except ValueError:
            deleted_at = None
        rows.append({"spec": e["spec"], "file": f.name, "name": name, "deleted_at": deleted_at,
                     "targets": len(e.get("targets") or []), "blocked": _blocked(e["spec"], name, names)})
    return sorted(rows, key=lambda r: r["deleted_at"] or 0, reverse=True)


def restore(file: str) -> dict[str, Any]:
    """Move an archived strategy back to its old path and give back its target rules. Raises EditError with the reasons when
    the path or the name is taken now, or the file is not in the archive."""
    from edgewise.strategies import targets

    entries = _index()
    e = next((x for x in entries if x.get("file") == file), None)  # only names the archive itself wrote
    src = TRASH / file if e else None
    if e is None or src is None or not src.is_file():
        raise EditError([f"\"{file[:80]}\" is not in the archive."])
    name = _name_of(src)
    problems = _blocked(e["spec"], name)
    if problems:
        raise EditError(problems)
    dest = ROOT / e["spec"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(src, dest)
    if e.get("targets"):
        targets.save(e["spec"], e["targets"])
    _write_index([x for x in entries if x is not e])
    return {"spec": e["spec"], "name": name}


def delete(path: Path) -> dict[str, Any]:
    """Archive a strategy: the file moves to data/cache/strategy-trash/ with a record of where it came from and its target
    rules, so `restore` can put both back. Saved tests and vault notes stay as evidence; grades skip a deleted strategy."""
    from edgewise.strategies import targets

    spec = path.relative_to(ROOT).as_posix()
    rules = targets.load().get(spec) or []
    if rules:
        targets.save(spec, [])  # needs the file, so before the move
    TRASH.mkdir(parents=True, exist_ok=True)
    dest = TRASH / f"{path.stem}-{time.strftime('%Y%m%d-%H%M%S')}.yaml"
    shutil.move(path, dest)
    _write_index([*_index(), {"spec": spec, "file": dest.name, "targets": rules}])
    return {"spec": spec, "trash": dest.relative_to(ROOT).as_posix() if dest.is_relative_to(ROOT) else dest.as_posix()}
