"""The two frozen books, design and sealed windows. Usage: final.py design|sealed. The rule comes from FROZEN below; FREEZE.md holds this file's hash."""
import hashlib
import json
import sys
from checks import *

FROZEN = dict(N=7, hi=("pay", 4), lo=-4, gate=0, cn=1, nx=3, maxd=60)
SIZE = dict(A=(5, .8), B=(8, 1.0))                                                   # slots, notional a leg over full capital when all are filled
BOOKS = dict(A=("binance", "bybit", 60, U("2021-01-01"), U("2024-01-01"), U("2026-12-01")), B=("binance", "hl", 40, U("2023-06-01"), U("2025-03-01"), U("2026-12-01")))


def joined():
    """Hyperliquid files of the two downloads put end to end in one folder; made only for the sealed read."""
    for k in ("1d", "fund"):
        out = D / f"hl_{k}_all"
        out.mkdir(exist_ok=True)
        for s in {f.name for t in ("design", "sealed") for f in (D / f"hl_{k}_{t}").glob("*.parquet")}:
            x = pd.concat([pd.read_parquet(f) for t in ("design", "sealed") if (f := D / f"hl_{k}_{t}/{s}").exists()])
            x[~x.index.duplicated()].sort_index().to_parquet(out / s)


def get(book_, end, sealed):
    va, vb, n = BOOKS[book_][:3]
    if book_ == "A":
        P = binance_bybit(end)
    else:
        if sealed:
            joined()
        P = binance_hl(end, "_all" if sealed else "_design")
    P["elig"] = eligible(P, n)
    return P


def table(P, b, A, B):
    va, vb = BOOKS[b][:2]
    r = dict(one=stats(trades(P, va, vb, **FROZEN), A, B, *SIZE[b]), two=stats(trades(P, va, vb, **FROZEN, k=2.0), A, B, *SIZE[b]))
    print(json.dumps({k: {q: (round(float(z), 2) if not isinstance(z, str) else z) for q, z in v.items()} for k, v in r.items()}, indent=0))


if __name__ == "__main__":
    sealed = sys.argv[1] == "sealed"
    src = b"".join((HERE / f).read_bytes() for f in ("spread.py", "rules.py", "final.py"))
    print("code", hashlib.sha256(src).hexdigest()[:16])
    if sealed:
        assert hashlib.sha256(src).hexdigest()[:16] in (HERE / "FREEZE.md").read_text(), "code is not the frozen code"
        assert not (HERE / "SEALED_READ.txt").exists(), "the sealed window has been read"
    for b in sys.argv[2:] or "AB":
        A, S, E = BOOKS[b][3:]
        P = get(b, E if sealed else S, sealed)
        print("book", b, BOOKS[b][:2], "coins", P["o_a"].shape[1])
        table(P, b, *((S, E) if sealed else (A, S)))
        run(P, *BOOKS[b][:2], *((S, E) if sealed else (A, S)), *SIZE[b], FROZEN)
        trades(P, *BOOKS[b][:2], **FROZEN).drop(columns=["path", "size"]).to_csv(HERE / f"trades_{b}_{sys.argv[1]}.csv", index=False)
