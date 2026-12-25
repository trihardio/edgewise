"""Read-only use of the live paper modules: no ledger is written, caches are copies, every request is made once and kept.

`import env` first. Then the live modules' `target(now)` can be called for any past moment since 21 December."""
from __future__ import annotations
import hashlib, json, os, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "src"))
SNAP, HTTP, CACHE = HERE / "data" / os.environ.get("SNAP", "snap_0723"), HERE / "data" / "http", HERE / "data" / "cache"
HTTP.mkdir(parents=True, exist_ok=True)

import lemma.screener.crypto as sc                       # noqa: E402
from lemma.data import binance_budget                    # noqa: E402
from lemma.forwardtest import bot                        # noqa: E402

_real, _lock = sc._get, threading.Lock()


def get(url: str, **params):
    """One request at a time, answers kept on disk by url and parameters."""
    p = HTTP / (hashlib.md5(json.dumps([url, params], sort_keys=True, default=str).encode()).hexdigest() + ".json")
    if p.exists():
        return json.loads(p.read_text())
    with _lock:
        if p.exists():
            return json.loads(p.read_text())
        for k in range(4):
            try:
                with binance_budget.bulk():
                    got = _real(url, **params)
                break
            except Exception as e:
                if k == 3 or getattr(e, "code", 0) in (400, 404):
                    raise
                time.sleep(3 * (k + 1))
        tmp = p.with_suffix(f".{os.getpid()}.tmp"); tmp.write_text(json.dumps(got)); os.replace(tmp, p)
        time.sleep(0.03)
        return got


def patch() -> None:
    """Every loaded lemma module gets the kept requests; writing a ledger raises."""
    def no(*a, **k): raise RuntimeError("paper_gap never writes a ledger")
    bot._write = no
    for name, m in list(sys.modules.items()):
        if name.startswith(("lemma.", "edgewise.")) and m is not None:
            if getattr(m, "_get", None) is _real:
                m._get = get
            c = getattr(m, "CACHE", None)
            if name.startswith(("lemma.forwardtest.", "edgewise.forwardtest.")) and isinstance(c, Path) and "paper_gap" not in str(c):
                m.CACHE = CACHE / c.name


def ledger(name: str, idx: bool = False) -> dict:
    return json.loads((SNAP / ("forward-bot-idx" if idx else "forward-bot") / f"{name}.json").read_text())
