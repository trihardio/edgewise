"""Before and after a "release" (vault/00-System/Trigger Words.md): is what strangers read and download still right?

    .venv/bin/python scripts/release_check.py          before the push: the README, private names, the commit's size, the download links, whether a new zip is due
    .venv/bin/python scripts/release_check.py --after  after the push: GitHub shows this README and offers this commit as the update

Everything is asked without a GitHub login, as a stranger would. Exit code 1 when something is wrong.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "trihardio/lemma"
ZIPS = ("Lemma-mac-arm64.dmg", "Lemma-mac-x64.dmg", "Lemma-windows-x64.zip")
PAGES = ("README.md", "docs/developing.md")
# The updater replaces the code and the screens. These parts of the app itself reach people only through a new zip (D-223).
ONLY_IN_ZIP = ("desktop/main.js", "desktop/home.js", "desktop/update.js", "desktop/app-name.js", "desktop/claude-login.js", "desktop/setup.html",
               "desktop/missing-ui.html", "desktop/package.json", "desktop/package-lock.json", "desktop/package.js", "desktop/icon")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip()


def page_problems(name: str, text: str, root: Path = ROOT) -> list[str]:
    """Links and pictures that point at nothing, and claims that stopped being true."""
    out = [f"{name}: it still calls the repo private"] if re.search(r"private (github )?repo|repo(sitory)? is private", text, re.IGNORECASE) else []
    anchors = {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in re.findall(r"^#+ (.+)$", text, re.MULTILINE)}
    for link in re.findall(r"\]\(([^)\s]+)\)", text):
        if link.startswith("#"):
            if link[1:] not in anchors:
                out.append(f"{name}: no heading for the link {link}")
        elif not re.match(r"https?:|mailto:", link) and not (root / name).parent.joinpath(link.split("#")[0]).exists():
            out.append(f"{name}: {link} does not exist")
    return out


def readme_problems(text: str, menu: str) -> list[str]:
    """`menu` is ui/src/components/AppMenu.tsx: every screen in it needs its row in the README."""
    out = [] if text.startswith("# Lemma\n") else ["README.md: the first line is not '# Lemma'"]
    out += [f"README.md: no download link for {z}" for z in ZIPS if f"/{REPO}/releases/latest/download/{z})" not in text]
    out += [f"README.md: '{step}' is missing from the first-open steps" for step in ("Open Anyway", "Run anyway") if step not in text]
    screens = re.findall(r"view: '\w+', label: '([^']+)'", menu)
    out += [f"README.md: the screen '{s}' is not described" for s in screens if f"| **{s}** |" not in text]
    return out if screens else [*out, "AppMenu.tsx: no screens found, so the README could not be compared with them"]


def commit_problems(sizes: dict[str, int]) -> list[str]:
    """What the commit would add, path to bytes. The repo is public and keeps everything for ever, so data does not belong in it."""
    total = sum(sizes.values()) / 1e6
    out = [f"{f} is {n / 1e6:,.0f} MB: too big for the repo" for f, n in sorted(sizes.items(), key=lambda x: -x[1])[:5] if n > 20e6]
    if total > 100:
        out.append(f"the commit would add {len(sizes):,} files, {total:,.0f} MB: put the data folders in .gitignore first")
    return out


def private_problems(account: str, home: str, root: Path = ROOT) -> list[str]:
    """Files a commit would publish that hold this computer's account name or home folder. It was in 151 public files until
    24 December 2026, and taking it out meant rewriting the history."""
    plain = account.lower() in ("user", "admin", "root", "runner", "ubuntu", "home", "lemma")  # a word anybody may write
    rx = re.compile(re.escape(home) if plain else rf"(?<![a-z]){re.escape(account)}(?![a-z])", re.IGNORECASE)
    got = subprocess.run(["git", "grep", "-Iilz", "--untracked", "-F", home if plain else account], cwd=root, capture_output=True, text=True,
                         encoding="utf-8", check=False).stdout.split("\0")
    bad = [f for f in got if f and rx.search((root / f).read_text(encoding="utf-8", errors="replace"))]
    return [f"{len(bad)} file(s) hold this computer's account name or home folder, for example {bad[0]}: write paths from the project folder"] if bad else []


def new_files() -> dict[str, int]:
    paths = [ROOT / p for p in git("ls-files", "-z", "--others", "--modified", "--exclude-standard").split("\0") if p]
    return {str(p.relative_to(ROOT)): p.stat().st_size for p in paths if p.is_file()}


def fetch(url: str, method: str = "GET") -> bytes:
    req = urllib.request.Request(url, method=method, headers={"User-Agent": "release-check"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def download_problems() -> list[str]:
    out = []
    for z in ZIPS:
        try:
            fetch(f"https://github.com/{REPO}/releases/latest/download/{z}", "HEAD")
        except OSError as e:
            out.append(f"{z} cannot be downloaded without a login: {e}")
    tag = json.loads(fetch(f"https://api.github.com/repos/{REPO}/releases/latest"))["tag_name"]
    commit = git("ls-remote", "origin", f"refs/tags/{tag}^{{}}", f"refs/tags/{tag}").split()[0]
    changed = git("diff", "--name-only", commit, "--", *ONLY_IN_ZIP).splitlines()
    if changed:
        out.append(f"the zips of {tag} are out of date ({', '.join(changed)}): run the workflow 'Desktop downloads' with a new tag after the push")
    return out


def after_problems() -> list[str]:
    out = []
    head = git("rev-parse", "HEAD")
    if git("ls-remote", "origin", "refs/heads/main").split()[0] != head:
        out.append("origin/main is not this commit: the push did not arrive")
    online = fetch(f"https://raw.githubusercontent.com/{REPO}/{head}/README.md").decode("utf-8") if not out else ""
    if not out and online.strip() != (ROOT / "README.md").read_text(encoding="utf-8").strip():
        out.append("the README on GitHub is not the one in this folder")
    update = json.loads(fetch(f"https://github.com/{REPO}/releases/download/app-update/update.json"))
    built = int(git("log", "-1", "--format=%ct")) * 1000
    if update["built"] < built:
        out.append("installed copies are not offered this commit yet: the workflow 'App update' is running, failed, or had nothing to do")
    return out


def main() -> int:
    problems = [p for n in PAGES for p in page_problems(n, (ROOT / n).read_text(encoding="utf-8"))]
    problems += readme_problems((ROOT / "README.md").read_text(encoding="utf-8"), (ROOT / "ui/src/components/AppMenu.tsx").read_text(encoding="utf-8"))
    problems += after_problems() if "--after" in sys.argv else private_problems(Path.home().name, str(Path.home())) + commit_problems(new_files()) + download_problems()
    print("\n".join(f"FIX  {p}" for p in problems) or "README, links and downloads are right.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
