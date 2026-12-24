"""Recorded open interest, first of each month (Tardis): was Gate's archive rewritten, and does open interest for the volume hold BEFORE Gate's own history starts (August 2020 to October 2023)?"""
from base import *
import re
P = Pan("2020-05-01"); O = D / "oi_rec"
def coin(s):
    s = re.sub(r"[-_]?(USDT|PERP|USD)(_UMCBL)?$", "", s).strip("-_"); s = re.sub(r"(1000000|10000|1000)$", "", s); return strip(s + "USDT")
def load(ex):
    r = [pd.read_parquet(f).assign(m=pd.Timestamp(f.stem[-7:] + "-01")) for f in sorted(O.glob(f"{ex}_*.parquet"))]; x = pd.concat(r); x = x[x.symbol.str.contains("USDT|-PERP")] if ex != "gate-io-futures" else x[x.symbol.str.endswith("_USDT")]; x["coin"] = x.symbol.map(coin); return x
# contract size at Gate from its own statistics: dollars / (contracts x price)
mult, chg = {}, {}; ST = {}
for f in (D / "gate_all").glob("*.parquet"):
    y = pd.read_parquet(f, columns=["t", "open_interest", "open_interest_usd", "mark_price"]); q = (y.open_interest_usd / (y.open_interest * y.mark_price)).replace([np.inf, 0], np.nan).dropna(); q = q[y.open_interest.reindex(q.index) > 20]
    if len(q): mult[f.stem] = float(q.head(60).median()); chg[f.stem] = float(q.max() / q.min()); ST[f.stem] = y.set_index("t").open_interest
def usd(ex):
    x = load(ex); k = x.coin.map(mult) if ex == "gate-io-futures" else 1.0; x["usd"] = x.oi * x.mark.fillna(x["last"]) * k; return x.pivot_table(index="m", columns="coin", values="usd", aggfunc="sum").replace(0, np.nan)
if __name__ == "__main__":
    print("Gate coins with a contract size", len(mult), "size changed more than 10% in the archive", sum(v > 1.1 for v in chg.values()), "examples", dict(sorted(chg.items(), key=lambda a: -a[1])[:6]))
    g = load("gate-io-futures"); print("months", g.m.nunique(), g.m.min().date(), g.m.max().date(), "coins by year", g.groupby(g.m.dt.year).coin.nunique().to_dict(), "without a contract size by year", {int(k): sorted(set(v.coin) - set(mult))[:12] + [len(set(v.coin) - set(mult))] for k, v in g.groupby(g.m.dt.year)})
    e = [(r.m, r.coin, r.oi_first, ST[r.coin].get(r.m - pd.Timedelta(days=1), np.nan), ST[r.coin].get(r.m, np.nan)) for r in g[(g.m >= "2023-11-01") & g.coin.isin(ST)].itertuples()]; e = pd.DataFrame(e, columns="m coin rec arch same".split()).dropna(subset=["arch"]); e = e[e.rec > 100]; d = np.log(e.arch / e.rec); d2 = np.log(e.same / e.rec)
    print("archive's last row of the month against the record at 00:00 of the first:", len(e), "pairs, median gap", round(float(d.median()), 4), "within 2%", round(float((d.abs() < .02).mean()), 3), "within 10%", round(float((d.abs() < .1).mean()), 3), "off by over 50%", round(float((d.abs() > .5).mean()), 4), "| the row of the first itself within 2%", round(float((d2.abs() < .02).mean()), 3), "by year within 10%", {int(k): round(float((v.abs() < .1).mean()), 3) for k, v in d.groupby(e.m.dt.year)})
    lv = pd.DataFrame(np.log(np.where(P.med1 > 0, P.med1, np.nan)), P.idx, P.coin); UU = {"100": P.uni(100), "50": P.uni(50), "200": P.uni(200)}
    def fact(d): y = np.log(d).reindex(columns=P.coin); y.index = y.index + pd.Timedelta(days=1); y = y.reindex(P.idx).ffill(limit=30); return y.to_numpy()   # recorded 00:00-00:30 of day 1, traded at 00:00 of day 2, held to the next month's day 2
    V = {ex: usd(ex) for ex in ("gate-io-futures", "bybit", "ftx", "binance-futures", "bitget-futures") if list(O.glob(f"{ex}_*.parquet"))}; F = {f"{k} OI / Binance volume": fact(v) - lv.to_numpy() for k, v in V.items()}; B = V.get("binance-futures")
    if B is not None: F.update({f"{k} OI / Binance OI": fact(v) - fact(B) for k, v in V.items() if k != "binance-futures"})
    rows = []
    def fixed(f, u, how):  # one book a month, formed on the first usable day and left to drift: no free resizing
        W = np.zeros(f.shape); day = np.flatnonzero(P.idx.day == 2)
        for t in day:
            w = sleeves(np.where(u[t], f[t], np.nan)[None], u[t][None], 1, how)[0]; W[t] = w
            for j in range(t + 1, min(t + 31, len(P.idx))):
                if P.idx[j].day == 2: break
                w = w * (1 + np.nan_to_num(P.ret[j - 1])); W[j] = np.where(np.isnan(P.ret[j]), 0, w)
        return W
    for nm, f in F.items():
        for un, u in UU.items():
            for how in ("fifth", "rank"):
                W = fixed(f, u, how); n1, gr, tn = book(P, W)
                for a, b in (("2020-08-02", "2023-10-31"), ("2023-11-01", "2026-12-22")):
                    t = (P.idx >= a) & (P.idx <= b); live = np.abs(W[t]).sum(1) > 0
                    if live.sum() < 200: continue
                    r = pd.Series(n1[t][live], P.idx[t][live]); s = st(r); mo = r.groupby(r.index.to_period("M")).sum(); rows.append([nm, un, how, a[:4], len(mo), round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"]), round(float(st(gr[t][live])["sh"]), 2), round(float(mo.mean() / mo.std() * len(mo) ** .5), 1), " ".join(f"{str(q)[2:]}:{st(v)['sh']:.1f}" for q, v in r.groupby(r.index.year))])
    print(pd.DataFrame(rows, columns="fact uni how from months cagr sh dd gross_sh t_months by_year".split()).to_string(index=False)); log([["recorded_oi", "|".join(map(str, r[:4])), r[5], r[6], r[7], r[8], r[10]] for r in rows])
