"""Team & Fund Exit: the live module (forwardtest/team_fund_exit.py) against the reviewer's rebuild, and the test fixture.

check    every post of the three channels through the module's reader, then 2025-01-01 to 2026-12-23 through its `tick`, on the reviewer's panel
fixture  April 2026 (RAVE included) for tests/test_team_fund_exit.py

PYTHONPATH=src .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round20/wire_team_fund_exit.py check
"""
import contextlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parent
sys.path.insert(0, str(R / "review_insider_crypto"))
from r6_team import C, F, G, H, J, O, P, Q, Z, daily, prep, run, stat, use

from lemma.forwardtest import bot
from lemma.forwardtest import team_fund_exit as te

ROOT = R.parents[2]
SYM = {c: str(Z["coins"][use[i]]) for i, c in enumerate(C)}
Q0 = np.nan_to_num(Q)
G0 = int(G[0].timestamp()) // te.BAR


def archive():
    """{channel: [(second, id, text)]} as the lab saved them, and the reviewer's repaired team events of those channels."""
    out = {}
    for ch in te.CHANNELS:
        rows = {}
        for line in (R / f"insider_crypto/data/tg_{ch}.jsonl").open(encoding="utf8"):
            p = json.loads(line)
            rows.setdefault(p["id"], (pd.Timestamp(p["t"]).timestamp(), p["id"], p["x"]))
        out[ch] = sorted(rows.values())
    E = pd.read_parquet(H / "data/lab_events_hash_fixed.parquet")
    return out, E[E.team & E.ch.isin(te.CHANNELS)]


def check():
    PO, E = archive()
    mine = {(ch, i, c) for ch, read in te.CHANNELS.items() for t, i, x in PO[ch] for c in read(x)}
    key = set(zip(E.ch, E.id, E.coin))
    print("posts", sum(map(len, PO.values())), "events: reviewer", len(key), "module", len(mine), "differ", len(key ^ mine))
    a = G.searchsorted(pd.Timestamp("2025-01-01"))
    T = prep(E)
    h, tr = run(T[T.i >= a], (42, 84), stop=.5)
    col, at = {s: J[c] for c, s in SYM.items()}, [0]

    def get(path, **p):
        i = at[0]
        if path == "exchangeInfo":
            return {"symbols": [{"symbol": s, "contractType": "PERPETUAL", "quoteAsset": "USDT", "status": "TRADING"} for s, j in col.items() if np.isfinite(O[i, j])]}
        if path == "ticker/bookTicker":
            return [{"symbol": s, "bidPrice": P[i, j], "askPrice": P[i, j], "bidQty": 1, "askQty": 1} for s, j in col.items() if np.isfinite(O[i, j])]
        j, k = col[p["symbol"]], p["startTime"] // (te.BAR * 1000) - G0
        if path == "fundingRate":
            return [{"fundingTime": (G0 + x + 1) * te.BAR * 1000, "fundingRate": F[x, j], "markPrice": P[x, j]} for x in range(k, i)]
        return [[(G0 + x) * te.BAR * 1000, O[x, j], 0, 0, 0, 0, 0, Q0[x, j]] for x in range(max(k, 0), min(k + p["limit"], i + 1)) if np.isfinite(O[x, j])]

    mem = {}
    te.cn.get, te.posts = get, lambda ch, s, u: [p for p in PO[ch] if s < p[0] <= u]
    bot._read, bot._write = lambda n, d, m="crypto": dict(mem.get(n, d)), lambda n, d, m="crypto": mem.__setitem__(n, d)  # never the real ledgers
    bot._lock, bot.settings, bot.lid_closed = contextlib.contextmanager(lambda m="crypto": (yield True)), lambda *a: {"running": True}, lambda: False
    eq, t0 = [], time.time()
    for at[0] in range(a, len(G) - 1):
        te.tick((G0 + at[0]) * te.BAR + 20.0)
        L = mem[te.FILE]
        assert not L["error"] and not L["killed"], (G[at[0]], L["error"])
        eq.append(L["equity"] / 1e5)
    e = pd.Series(eq, G[a:a + len(eq)])
    opened = [(pd.Timestamp(int(t["opened"] // te.BAR) * te.BAR, unit="s"), t["legs"][0]["sym"] if "legs" in t else t["symbol"][8:-2]) for t in L["trades"] + L["open"]]
    print("looks", len(e), "in %.0f s" % (time.time() - t0), "| trades", len(opened), "same as the reviewer's:", sorted(opened) == sorted((t, SYM[c]) for t, c in zip(tr.t, tr.coin)))
    print("largest gap of the account's value %.5f%%" % (100 * float((e / h[e.index] - 1).abs().max())), stat(daily(e, "2025-01-02")))


def fixture():
    PO, E = archive()
    a, stop, end = (int(G.searchsorted(pd.Timestamp(d))) for d in ("2026-04-01", "2026-04-20", "2026-05-06"))
    T = prep(E)
    T = T[(T.i >= a) & (T.i < stop)]
    h, tr = run(T, (42, 84), stop=.5)
    lo, hi = (pd.Timestamp(d).timestamp() for d in ("2026-04-01", "2026-04-20"))
    ev = [(ch, int(i), c) for ch, i, c, t in zip(E.ch, E.id, E.coin, E.t) if lo - 600 - te.BAR < t.timestamp() <= hi - 600]
    keep, rng = {(ch, i) for ch, i, _ in ev}, np.random.default_rng(1)
    posts = {}
    for ch, rows in PO.items():
        inside = [r for r in rows if lo - 600 - te.BAR < r[0] <= hi - 600]
        other = [r for r in inside if (ch, r[1]) not in keep]
        some = {other[k][1] for k in rng.choice(len(other), 12, replace=False)}  # posts that must give nothing
        before = [r for r in rows if r[0] <= lo - 600 - te.BAR][-1:]
        posts[ch] = [(t, i, x) for t, i, x in before + inside if (ch, i) in keep or i in some or (t, i, x) in before]
    coins = sorted({c for _, _, c in ev if c in J and c not in te.MAJORS}) + ["BTC", "ETH"]
    s = slice(a - 181, end + 1)
    j = [J[c] for c in coins]
    meta = {"coins": [SYM[c] for c in coins], "start": G0 + a - 181, "first": G0 + a, "stop": G0 + stop, "end": G0 + end, "events": ev, "posts": posts,
            "trades": [(int(t.timestamp()) // te.BAR, SYM[c]) for t, c in zip(tr.t, tr.coin)]}
    out = ROOT / "tests/fixtures/round20/team_fund_exit.npz"
    np.savez_compressed(out, O=O[s][:, j].astype("float32"), Q=Q0[s][:, j].astype("float32"), F=F[s][:, j].astype("float32"), equity=h.to_numpy()[a:end + 1],
                        meta=np.frombuffer(json.dumps(meta, ensure_ascii=False).encode("utf-8"), dtype="uint8"))
    print(out.stat().st_size, "bytes", len(ev), "events", sum(map(len, posts.values())), "posts", len(coins), "coins", meta["trades"], "end", h.iloc[end], stat(daily(h, "2026-04-02", "2026-05-06")))


if __name__ == "__main__":
    {"check": check, "fixture": fixture}[sys.argv[1]]()
