"""The switch as its own book on index-like baskets. Every January pick the 10 best of 49 dials by Sharpe over cash since 2004; chain 2008 on. Off-money in rupiah cash or half SPY half gold."""
from rot import *
F, Y, cash, idx, R, B, on, off = setup(); W = dials(F, R); X = F.X; BASE = {"200-day": (X > X.rolling(200).mean()) * 1., "breadth 40%": (F.br50 > .4) * 1., "breadth 50%": (F.br50 > .5) * 1., "50/200": (X.rolling(50).mean() > X.rolling(200).mean()) * 1.}
A = {"IHSG": (X.pct_change().fillna(0), .006), "top45": (F.bk, .0061), "next100": (F.bs, .008), "half top45 half next100": ((F.bk + F.bs) / 2, .007)}
KEEP = {}
for n, (r, c) in A.items():
    for o in ("cash", "sg"):
        of = off[o].reindex(idx).fillna(0); z = lambda w, kk=1., lg=2: rot(w, r["2003":], of, o, 0., side_on=c, k=kk, lag=lg); print("==", n, "| off:", o, "|", line("held", r["2008":]))
        for b, w in BASE.items(): q = z(w)["2008":]; print("  ", line(b, q), "2x", met(z(w, 2.)["2008":])["cagr"])
        Z = pd.DataFrame({k: z(w) for k, w in W.items()}); ex = Z.sub(cash.reindex(Z.index), axis=0); out, pk = [], {}
        Z2 = pd.DataFrame({k: z(w, 2.) for k, w in W.items()})
        def ch(ZZ, k=10):
            o_ = []
            for y in range(2008, 2027): h = (ZZ.sub(cash.reindex(ZZ.index), axis=0)).loc["2004":str(y - 1)]; p = (h.mean() / h.std()).sort_values(ascending=False).index[:k]; pk[y] = list(p[:2]); o_.append(ZZ[p].loc[str(y)].mean(axis=1))
            return pd.concat(o_)
        q = ch(Z); m0 = mets(Z["2008":]); print("  ", line("dial chain", q), "over cash Sh", met(q - cash.reindex(q.index))["sh"], "2x", met(ch(Z2))["cagr"], "| all 49: median", m0.median().round(2).to_dict()); print("     ", yrs(q), pk[2008], pk[2026]); KEEP[f"{n}|{o}"] = q
pd.DataFrame(KEEP).to_parquet(D / "own.parquet")
