"""Panels as (days x names) float32 arrays. load('au') / load('sg') -> dict. `panel.py au|sg` builds the cache and prints checks."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"

def ff(a):
    """last known value down each column"""
    ix = np.where(np.isfinite(a), np.arange(len(a))[:, None], 0); np.maximum.accumulate(ix, axis=0, out=ix); return a[ix, np.arange(a.shape[1])]

def wide(d, ci, di, shape, col):
    a = np.full(shape, np.nan, "float32"); a[di, ci] = d[col].to_numpy("float32"); return a

def splits(o, c, val, up=1.9, dn=.55, calm=3.0, calm_dn=1.5):
    """factor per day by which earlier prices are multiplied. A big gap at normal money traded is a share split or consolidation; news brings a flood of money."""
    T, N = c.shape; pc = np.full_like(c, np.nan); pc[1:] = ff(c)[:-1]
    for t, j in np.argwhere((c / pc > 3) | (c / pc < .33)):  # one wrong print that is undone by the next trade
        nx = c[t + 1:t + 40, j]; nx = nx[np.isfinite(nx)]
        if len(nx) and abs(nx[0] / pc[t, j] - 1) < .3: o[t, j] = c[t, j] = pc[t, j]
    pc[1:] = ff(c)[:-1]; k = c / pc; odd = ((o / pc >= up) & (k < 1.6)) | ((o / pc <= dn) & (k > .65)); o[odd] = c[odd]  # wrong open, right close
    g = o / pc; hit = np.argwhere((g >= up) | (g <= dn)); f = np.ones_like(c); log = []
    for t, j in hit:
        a = val[max(0, t - 40):t, j]; b = val[t:t + 5, j]; a = np.nansum(a) / max(np.isfinite(a).sum(), 1); b = np.nansum(b) / max(np.isfinite(b).sum(), 1)
        ok = g[t, j] > 15 or (b < (calm if g[t, j] > 1 else calm_dn) * a and np.isfinite(a) and a > 0)  # real crashes bring more money, so doubt counts as a loss
        log.append((t, j, float(g[t, j]), b / a if a > 0 else np.nan, ok))
        if ok: f[t, j] = g[t, j]
    return f, log

def au(y0=1997):
    d = pd.read_parquet(D / "au.parquet"); d = d[d.code.astype(str).str.fullmatch(r"[A-Z0-9]{3}") & (d.c > 0)]
    dates = np.sort(d.date.unique()); n = d.groupby("date").size(); dates = dates[n.reindex(dates).to_numpy() > 200]; d = d[d.date.isin(dates)]
    codes, ci = np.unique(d.code.astype(str), return_inverse=True); di = np.searchsorted(dates, d.date.to_numpy()); S = (len(dates), len(codes))
    d["val"] = (d.c * d.v).astype("float32"); d["o"] = d.o.where(d.o > 0, d.c)
    A = {k: wide(d, ci, di, S, k) for k in ("o", "h", "l", "c", "val")}
    tr = np.isfinite(A["c"]); f0, l0 = tr.argmax(0), len(tr) - 1 - tr[::-1].argmax(0); gone = np.where(l0 < len(tr) - 10)[0]; used = set(); drop = []
    for j in gone[np.argsort(l0[gone])]:  # a code that stops while a new one starts within three sessions at the same price is the same company renamed
        q = [k for k in np.where((f0 > l0[j]) & (f0 <= l0[j] + 3))[0] if k not in used and abs(A["o"][f0[k], k] / A["c"][l0[j], j] - 1) < .08]
        if len(q) == 1:
            k = q[0]; used.add(k); drop.append(j)
            for x in A: A[x][:f0[k], k] = A[x][:f0[k], j]
            f0[k] = f0[j]
    print("codes linked to a new code", len(drop)); keep = np.setdiff1d(np.arange(S[1]), drop); A = {x: A[x][:, keep] for x in A}; codes = codes[keep]; S = (S[0], len(keep))
    pc = np.vstack([np.full((1, S[1]), np.nan), ff(A["c"])[:-1]]); bad = (A["c"] / pc > 5) & (A["o"] / pc < 1.9)  # XAM 2012: the open printed in dollars, the close in cents
    A["o"][bad] = A["c"][bad]; f, log = splits(A["o"], A["c"], A["val"]); raw = A["c"].copy()
    back = np.cumprod(f[::-1], axis=0)[::-1]; back = np.vstack([back[1:], np.ones((1, S[1]), "float32")]).astype("float32")  # later factors act on earlier prices
    adj = {k: A[k] * back for k in ("o", "h", "l", "c")}
    tick = np.where(raw < .1, .001, np.where(raw < 2, .005, .01)).astype("float32")
    cost = ff(.001 + tick / raw * .5 + .0005)  # commission 0.08-0.10%, half a tick, plus 5 bps
    return dict(dates=dates, codes=codes, raw=ff(raw), **adj, val=A["val"], buy=cost, sell=cost, log=log, tick=ff(tick / raw))

BADNAME = r"W\d{6}|\bW\d{4,}|ETF|NCPS|%|BOND|ZPC|LYXOR|DBXT|DBX|ISHARE|\bPREF|\bRTS|RIGHTS|\bNIL|\bECW|\bEPW|WARR|\bCW\d|MBECW|\bMBE|NOTE|\bPERP|\bSDR|\bX@|FUND 1|SPDR|GOLD SHARES|\bADR|\bDLC|\d+X(LONG|SHORT)|AMUNDI|PHILLIP S|NIKKO AM|XT ?FTSE|CPS|\bR\d{6}|INDEX|\$CR|\bNC\d|LION-|CSOP|UOBAM"

def sg():
    import duckdb
    q = duckdb.connect(); q.execute("set memory_limit='900MB'")
    q.execute(f"""create table t as select cast(date as date) as date, code, name, rem, high, low, "last", chg, vol, bid, ask, "open", value from read_parquet('{D}/sg/*.parquet')
        where date >= '1998-01-01' and cur in ('SGD','S$') and code <> '' and (mkt like '%MAINBOARD%' or mkt like 'CATALIST%' or mkt like '%SESDAQ%') and not regexp_matches(upper(name), '{BADNAME}')""")
    q.execute("""create table t2 as with a as (select *, lag(date) over w as d0, lag(name) over w as n0, lag("last") over w as l0 from t window w as (partition by code order by date)),
        b as (select * exclude (d0, n0, l0), sum((left(upper(name),4) <> left(upper(n0),4) and (date - d0 > 30 or "last" / nullif(l0,0) > 2 or "last" / nullif(l0,0) < .5))::int) over (partition by code order by date) as k from a)
        select * exclude (k) replace (case when coalesce(k,0) > 0 then code || '#' || k else code end as code) from b"""); q.execute("drop table t; alter table t2 rename to t")  # a code handed to another company is another name
    q.execute("create table keep as select code from t group by code having sum((vol>0)::int) > 60 and max(value) > 20000 and count(*) > 120"); q.execute("delete from t where code not in (select code from keep)")
    n = q.execute("select date, count(*) as n from t group by 1 having count(*) > 150 order by 1").fetchdf(); dates = n.date.to_numpy(); d0 = pd.Series(np.arange(len(dates)), index=dates)
    names = q.execute("select code, arg_max(name, date) as nm, min(date) as a, max(date) as b from t group by 1 order by 1").fetchdf(); codes = names.code.to_numpy(str); cx = pd.Series(np.arange(len(codes)), index=codes); S = (len(dates), len(codes)); A = {}
    for k, e in dict(c='case when vol>0 and "last">0 then "last" end', q='case when "last">0 then "last" end', o='case when vol>0 and "open">0 then "open" when vol>0 and "last">0 then "last" end', h='case when vol>0 then high end', l='case when vol>0 then low end', val='value', bid='case when bid>0 then bid end', ask='case when ask>0 then ask end', chg='chg',
                     xd="(rem like '%XD%')::int", cd="(rem like '%CD%')::int", xo="(regexp_matches(rem,'X[BERAO]'))::int", susp="(rem like '%SUSP%')::int").items():
        x = q.execute(f"select date, code, {e} as x from t").fetchdf(); a = np.full(S, np.nan, "float32"); i = d0.reindex(x.date).to_numpy(); ok = np.isfinite(i); a[i[ok].astype(int), cx.reindex(x.code[ok]).to_numpy().astype(int)] = x.x[ok].to_numpy("float32"); A[k] = a
    listed = np.isfinite(A["bid"]) | np.isfinite(A["ask"]) | np.isfinite(A["q"]); f, log = splits(A["o"], A["c"], A["val"]); raw = A["c"].copy()
    pc = np.vstack([np.full((1, S[1]), np.nan), ff(A["c"])[:-1]]); g = A["o"] / pc; xo = np.nan_to_num(A["xo"]) > 0; x1 = xo & ~np.vstack([np.zeros((1, S[1]), bool), xo[:-1]]); m = x1 & ((g < .93) | (g > 1.08)) & (f == 1); f[m] = g[m]
    xd = np.nan_to_num(A["xd"]) > 0; xd = xd & ~np.vstack([np.zeros((1, S[1]), bool), xd[:-1]]); gd = np.where(xd & np.isfinite(g) & (f == 1), np.clip(g, .8, 1.05), 1).astype("float32")  # the ex-day gap stands in for the unknown dividend
    bk = lambda f: np.vstack([np.cumprod(f[::-1], axis=0)[::-1][1:], np.ones((1, S[1]), "float32")]).astype("float32")
    b = bk(f); bd = bk(gd); ref = (A["q"] - A["chg"]); print("exchange reference price on ex-bonus/entitlement days / last close:", np.nanpercentile((ref / pc)[m], [10, 50, 90]).round(3), "gap", np.nanpercentile(g[m], [10, 50, 90]).round(3), "n", int(m.sum()))
    r0 = ff(raw); fee = .0012  # 0.08% commission + 0.0325% clearing + 0.0075% access, GST on the commission
    buy = np.where(np.isfinite(A["ask"]), A["ask"] / r0 - 1, np.nan) + fee; sell = np.where(np.isfinite(A["bid"]), 1 - A["bid"] / r0, np.nan) + fee; two = np.isfinite(A["ask"]) & np.isfinite(A["bid"]) & (A["ask"] >= A["bid"])
    return dict(dates=dates, codes=codes, names=names.nm.to_numpy(str), raw=r0, **{k: A[k] * b for k in ("o", "h", "l", "c")}, divadj=bd, val=A["val"], buy=buy.astype("float32"), sell=sell.astype("float32"), two=two, listed=listed, spr=np.where(two, (A["ask"] - A["bid"]) / r0, np.nan).astype("float32"), xd=xd, cd=np.nan_to_num(A["cd"]) > 0, log=log)

def hk():
    """Yahoo prices of companies that ever reported a buyback; `ord2` marks the days after the first report, so the list is one known at the time. About 10% of the names have no price."""
    g = pd.read_parquet(D / "hkbb.parquet"); g = g[(g.code < 10000) & (g.type.str.contains("ORD|H SH", regex=True))]; first = g.groupby("code").file.min(); X = {}
    for c in first.index:
        f = D / "yh" / f"{c:04d}.HK.parquet"
        if f.exists(): X[c] = pd.read_parquet(f)
    n = pd.Series(1, index=np.concatenate([x.index.to_numpy() for x in X.values()])).groupby(level=0).sum(); dates = n.index[n > 100]; codes = np.array(list(X)); T = len(dates); A = {k: np.full((T, len(codes)), np.nan, "float32") for k in ("o", "h", "l", "c", "val", "xd")}
    for j, c in enumerate(codes):
        x = X[c].reindex(dates); x = x.where((x.close > 0) & (x.volume > 0)); k = x.adj / x.close; r = x.adj / x.adj.ffill().shift(); wrong = (r > 4) | (r < .12); k[wrong] = np.nan
        for a, b in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close")): A[a][:, j] = (x[b].where(x[b] > 0, x.close) * k)
        A["val"][:, j] = x.close * x.volume; A["xd"][:, j] = X[c]["div"].reindex(dates).fillna(0) > 0
    raw = np.stack([X[c].close.reindex(dates).ffill().to_numpy("float32") for c in codes], 1); tick = np.select([raw < .25, raw < .5, raw < 10, raw < 20, raw < 100, raw < 200], [.001, .005, .01, .02, .05, .1], .2)
    cost = (.0029 + .75 * np.minimum(tick / raw, .05)).astype("float32")  # a side: stamp duty 0.10%, levies 0.01%, commission 0.08%, slippage 0.10%, three quarters of a tick
    known = dates.to_numpy()[:, None] > first.reindex(codes).to_numpy()[None]
    return dict(dates=dates.to_numpy(), codes=codes.astype(str), raw=raw, **{k: A[k] for k in ("o", "h", "l", "c", "val")}, buy=cost, sell=cost, xd=A["xd"] > 0, known=known, log=[])

def my():
    """Yahoo prices of today's Main and ACE market companies in Malaysia. Dead names are missing."""
    q = pd.read_csv(D / "my_list.csv", dtype=str); col = next(c for c in q if "code" in c.lower()); X = {}
    for c in q[col]:
        f = D / "yh" / f"{c}.KL.parquet"
        if f.exists(): X[c] = pd.read_parquet(f)
    n = pd.Series(1, index=np.concatenate([x.index.to_numpy() for x in X.values()])).groupby(level=0).sum(); dates = n.index[(n > 100) & (n.index >= "2001-01-01")]; codes = np.array(list(X)); T = len(dates); A = {k: np.full((T, len(codes)), np.nan, "float32") for k in ("o", "h", "l", "c", "val", "xd", "raw")}
    for j, c in enumerate(codes):
        x = X[c].reindex(dates); x = x.where((x.close > 0) & (x.volume > 0)); k = x.adj / x.close; r = x.adj / x.adj.ffill().shift(); k[(r > 4) | (r < .12)] = np.nan
        for a, b in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close")): A[a][:, j] = (x[b].where(x[b] > 0, x.close) * k)
        A["raw"][:, j] = x.close.ffill(); A["val"][:, j] = x.close * x.volume; A["xd"][:, j] = X[c]["div"].reindex(dates).fillna(0) > 0
    raw = A["raw"]; tick = np.where(raw < 1, .005, np.where(raw < 10, .01, .02)); cost = (.0035 + .5 * tick / raw).astype("float32")  # a side: stamp duty 0.10%, clearing 0.03%, commission 0.08%, currency and slippage 0.14%, half a tick
    return dict(dates=dates.to_numpy(), codes=codes.astype(str), raw=raw, **{k: A[k] for k in ("o", "h", "l", "c", "val")}, buy=cost, sell=cost, xd=A["xd"] > 0, log=[])

def dead(c, tail=10, hair=.5, quiet=.01):
    """last printed day of names that stop before the data end, and the loss charged: none when the last 20 days were quiet (cash bid), else `hair`"""
    T, N = c.shape; tr = np.isfinite(c); last = T - 1 - np.argmax(tr[::-1], axis=0); dd = np.where(last < T - tail, last, -1); L = np.zeros(N, "float32"); F = ff(c)
    for j in np.where(dd >= 0)[0]:
        x = F[max(0, dd[j] - 20):dd[j] + 1, j]; r = np.diff(np.log(x[x > 0])); L[j] = 0 if len(r) > 10 and r.std() < quiet else hair
    return dd, L

if __name__ == "__main__":
    m = sys.argv[1]; A = {"au": au, "sg": sg, "hk": hk, "my": my}[m](); np.savez(D / f"{m}_panel.npz", **{k: v for k, v in A.items() if k != "log"})
    dt = pd.DatetimeIndex(A["dates"]); print(m, A["c"].shape, dt[0].date(), dt[-1].date()); G = pd.DataFrame(A["log"], columns=["t", "j", "g", "money", "split"]); G["y"] = dt[G.t.astype(int)].year
    if not len(G): sys.exit()
    print(G.groupby("y").agg(gaps=("g", "size"), splits=("split", "sum")).T.to_string()); G["date"] = dt[G.t]; G["code"] = A["codes"][G.j]; G.to_parquet(D / f"{m}_gaps.parquet")
    dd, L = dead(A["c"]); print("names", len(dd), "gone", (dd >= 0).sum(), "gone quietly", ((dd >= 0) & (L == 0)).sum())
    c = ff(A["c"]); r = c[1:] / c[:-1] - 1; print("days over +200%:", int((r > 2).sum()), " under -70%:", int((r < -.7).sum()))
    if m == "sg":
        two, spr, y = A["two"], A["spr"], dt.year; v = np.nan_to_num(A["val"])
        print(pd.DataFrame({"names": [int(np.isfinite(A["c"][y == k]).any(0).sum()) for k in np.unique(y)], "liquid": [int((np.median(v[y == k], 0) > 1e5).sum()) for k in np.unique(y)], "spread%": [round(100 * float(np.nanmedian(spr[y == k][v[y == k] > 1e5])), 2) for k in np.unique(y)], "xd": [int(A["xd"][y == k].sum()) for k in np.unique(y)]}, index=np.unique(y)).T.to_string())
        rng = np.random.default_rng(1); print(", ".join(rng.choice(A["names"], 40, replace=False)))
