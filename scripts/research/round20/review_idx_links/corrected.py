"""Corrected rolling chain, marked every day: the lab's own choice rule, the hand-read 2007-14 lists, my prices and fills. Also the fixed rule for comparison."""
import numpy as np, pandas as pd
import rebuild as R
from rebuild import ME, BUY, SELL, tick
from chain2 import B, T, tv
from chain import old_events
S = pd.read_pickle(ME / "grid.pkl")[2]; px = R.prices(sorted({c for t in T.values() for c in t.code})).set_index(["code", "date"]).close; D = S[(S >= "2015-01-01") & (S <= "2026-12-21")]


def daily(k, years, cost=1.0, eq0=100e6):
    r = pd.Series(0.0, D); t = T[k]; t = t[t.why.isin(("ok", "limit up")) & t.buy.dt.year.isin(years)]
    for day, g in t.groupby("buy"):
        w = min(.34, 1 / len(g))
        for x in g[g.why == "ok"].itertuples():
            cb = (x.px + cost * tick(x.px, day)) * (1 + cost * BUY); m = np.floor(min(w * eq0, .05 * x.adv) / (cb * 100)) * 100 * cb / eq0; days = S[(S > day) & (S <= x.sell)]; v0 = 1.0
            for d in days:
                c = px.get((x.code, d), np.nan); c = c if c > 0 else v0 * cb; v = (c - cost * tick(c, d)) * x.q * (1 - cost * SELL) / cb if d == x.sell else c / cb; r[d] += m * (v - v0); v0 = v
    return r


def st(r):
    e = (1 + r).cumprod(); n = len(r) / 243; y = (1 + r).groupby(r.index.year).prod() - 1; best = y.idxmax()
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / n) - 1), 2), sharpe=round(r.mean() / r.std() * 243 ** .5, 2), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1), no_best=round(100 * ((1 + y.drop(best)).prod() ** (1 / (len(y) - 1)) - 1), 2), years=(100 * y).round(1).to_dict())


if __name__ == "__main__":
    pk = {y: max(B, key=lambda k: tv(B[k], y, "2007", "m", 8)) for y in range(2015, 2027)}; print(pk)
    for c in (1., 2.): r = sum(daily(k, [y for y in pk if pk[y] == k], c) for k in set(pk.values())); print("corrected chain, cost x", c, st(r)); c == 1 and r.rename("ret").rename_axis("date").to_csv(ME / "returns_index_exit_auction_corrected.csv")
    for c in (1., 2.): print("fixed rule all/20bn/1 session, cost x", c, st(daily((False, 20.0, 1), range(2015, 2027), c)))
    F = {"2025-09-19": "BDMN BEST TEBE PSSI MTMH KKGI SMBR UCID", "2026-06-19": "DSSA DAAZ HILL MLIA GOTO NCKL DOID CNMA", "2026-09-18": "SILO BSDE BBYB BJBR BTPS LPKR LPPF MNCN PNLF SMRA SCMA ADHI ASSA ALII AGRO BVIC CASS CFIN BWPT CMNP WOOD DILD JKON OMED KEEN MAIN MFIN ABBA MSTI HEAL MLPL PBID PANS PNIN PTPP PRDA RALS ISSP TPMA", "2026-12-18": "BRIS MTEL TBIG MAPI TKIM MAYA IMAS MLBI SAME CLEO SSMS SGRO TMAS TSPC"}
    ev = pd.DataFrame([dict(review=d, effective=pd.Timestamp(d), code=c, stdel=False, sell=True) for d, v in F.items() for c in v.split()]); q = R.prices(sorted(set(ev.code)))
    for fl in (1e9, 5e9, 20e9): t = R.trades(ev, q, floor=fl, sess=S); k = t[t.why == "ok"]; print(f"FTSE exits floor {fl / 1e9:.0f}bn: n {len(k)} gross {100 * k.gross.mean():+.2f}% net {100 * k.ret.mean():+.2f}% by date", (100 * k.groupby("review").ret.mean()).round(1).to_dict(), k.groupby("review").size().to_dict())
