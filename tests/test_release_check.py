"""The README strangers follow stays true: links, pictures, download names, and a row for every screen."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import release_check as rc

MENU = (ROOT / "ui/src/components/AppMenu.tsx").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")


def test_the_pages_are_right_today():
    problems = [p for n in rc.PAGES for p in rc.page_problems(n, (ROOT / n).read_text(encoding="utf-8"))]
    assert problems + rc.readme_problems(README, MENU) == []


def test_the_faults_of_december_2026_are_caught():
    stale = README.replace("# Lemma\n", "# Lemma (Lemma)\n", 1).replace("Lemma-windows-x64.zip)", "gone.zip)").replace("| **World** |", "| |")
    found = "\n".join(rc.readme_problems(stale, MENU))
    assert "first line" in found and "Lemma-windows-x64.zip" in found and "'World'" in found
    bad = rc.page_problems("README.md", "You need access to this private repo. [a](#nowhere) ![b](docs/images/none.png)")
    assert len(bad) == 3


def test_big_data_does_not_go_into_the_public_repo():
    assert rc.commit_problems({"README.md": 9_000, "docs/images/world.png": 600_000}) == []
    assert len(rc.commit_problems({"a.bin": 60_000_000, "b.bin": 60_000_000})) == 3


def test_a_menu_it_cannot_read_is_a_fault_not_a_pass():
    assert rc.readme_problems(README, "") != []


def test_the_account_name_never_goes_into_the_public_repo(tmp_path):
    rc.subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / ".gitignore").write_text("own/\n", encoding="utf-8")
    (tmp_path / "own").mkdir()
    (tmp_path / "own/log.txt").write_text("/Users/jodoe/x", encoding="utf-8")  # ignored, so never published
    (tmp_path / "a.md").write_text("banjodoette", encoding="utf-8")  # only part of a longer word
    assert rc.private_problems("jodoe", "/Users/jodoe", tmp_path) == []
    (tmp_path / "b.py").write_text('R = "/Users/JoDoe/app/"', encoding="utf-8")
    assert "b.py" in rc.private_problems("jodoe", "/Users/jodoe", tmp_path)[0]
    (tmp_path / "c.md").write_text("the user pressed it", encoding="utf-8")
    assert rc.private_problems("user", "/home/user", tmp_path) == []
