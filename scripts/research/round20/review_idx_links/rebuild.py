"""Own rebuild: IDX stocks MSCI deletes, bought at the effective-date close, sold at a later close. Raw exchange closes from 2020,
Yahoo closes un-split to the real price before that. Everything here was written before opening the lab's code."""
import glob, json, pathlib
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; ROOT = ME.parents[3]; RES = ROOT / "scripts/research"; R13 = ROOT / "data/results/research/idx_round13/w3_events"
CUT = pd.Timestamp("2020-01-02")
EXTRA = {"PEMBANGUNAN PERUMAHAN": "PTPP", "NUSANTARA PROPERTI INTL": "NATO", "HOLCIM INDONESIA": "SMCB", "PP LONDON SUMATRA INDO": "LSIP",
         "CIPUTRA PROPERTY": "CTRP", "CIPUTRA SURYA": "CTRS", "SEKAWAN INTIPRATAMA": "SIAP", "INOVISI INFRACOM": "INVS", "SIGMAGOLD INTI PERKASA": "TMPI"}


def events():
    L = pd.read_csv(ME / "msci_lists.csv", parse_dates=["announce", "effective"], keep_default_na=False); L = L[L.side != "NONE"]
    m = pd.read_csv(R13 / "msci_names.csv", keep_default_na=False); mp = {**dict(zip(m.msci_name, m.code)), **EXTRA}; L["code"] = L.name.map(mp).fillna("")
    L["code"] = np.where(L.code == "", "?" + L.name, L.code)
    g = L.groupby(["review", "announce", "effective", "code"]).apply(lambda x: pd.Series({"stdel": ((x.list == "ST") & (x.side == "DEL")).any(), "scdel": ((x.list == "SC") & (x.side == "DEL")).any(),
        "stadd": ((x.list == "ST") & (x.side == "ADD")).any(), "scadd": ((x.list == "SC") & (x.side == "ADD")).any(), "name": x["name"].iloc[0]}), include_groups=False).reset_index()
    g["sell"] = g.stdel | (g.scdel & ~g.stadd); return g.sort_values(["effective", "code"])


def prices(codes):
    c = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value", "bid_vol", "offer_vol", "nr_value"]
    o = pd.concat([pd.read_parquet(f, columns=c, filters=[("code", "in", codes)]) for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet")))]
                  + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=c, filters=[("code", "in", codes)])])
    o["date"] = pd.to_datetime(o.date); o = o.drop_duplicates(["date", "code"], keep="last")
    s = ["IDX:" + x for x in codes]; f = [("sym", "in", s), ("day", "<", CUT)]
    y = pd.read_parquet(RES / "round14/w1_idx_bear/cache/panel.parquet", filters=f); d = pd.read_parquet(RES / "round14/w1_idx_bear/cache/divs.parquet", filters=f)
    y = y.merge(d, on=["day", "sym"]); y["code"] = y.sym.str[4:]; k = y.close_raw / y.close                       # undo dividend adjustment
    for q in ("open", "high", "low"): y[q] = y[q] * k
    sp = json.load(open(R13 / "splits.json")); y["sf"] = 1.0
    for sym, g in y.groupby("sym"):
        for day, ratio in sp.get(sym, []):
            y.loc[g.index[g.day < pd.Timestamp(day)], "sf"] *= ratio
    y["value"] = y.close_raw * y.volume; y["close"] = y.close_raw
    for q in ("open", "high", "low", "close"): y[q] = y[q] * y.sf
    y = y.rename(columns={"day": "date"}).sort_values(["code", "date"]); y["prev"] = y.groupby("code").close.shift(1)
    y["dividend"] = y.dividend * y.sf
    return pd.concat([y[["date", "code", "prev", "open", "high", "low", "close", "volume", "value", "dividend"]], o]).sort_values(["code", "date"])


def tick(p, day):
    if day < pd.Timestamp("2014-01-06"): return 1 if p < 200 else 5 if p < 500 else 10 if p < 2000 else 25 if p < 5000 else 50
    if day < pd.Timestamp("2016-05-02"): return 1 if p < 500 else 5 if p < 5000 else 25
    return 1 if p < 200 else 2 if p < 500 else 5 if p < 2000 else 10 if p < 5000 else 25


BUY, SELL = .0015, .0025


def trades(ev, px, hold=1, floor=20e9, std=False, lag=0, cal=None, sess=None):
    """One row per candidate. ret is per rupiah at the closing print, after commission, tax and one tick a side."""
    out = []; by = {c: g.set_index("date") for c, g in px.groupby("code")}
    for e in ev[ev.stdel if std else ev.sell].itertuples():
        r = dict(review=e.review, eff=e.effective, code=e.code, std=e.stdel); out.append(r); g = by.get(e.code)
        i = sess.searchsorted(e.effective, side="right") - 1 + lag; day = sess[i]; r["buy"] = day
        if g is None: r["why"] = "no price file"; continue
        h = g[g.index < day]; hist = h.value.reindex(sess[i - 20:i]).fillna(0); r["adv"] = hist.mean()
        if day not in g.index or not g.volume.get(day, 0) > 0: r["why"] = "no trade that day"; continue
        if r["adv"] < floor: r["why"] = "thin"; continue
        b = g.loc[day]; r.update(px=b.close, chg=b.close / b.prev - 1, dayval=b.value, offer0=b.get("offer_vol", np.nan) == 0)
        if b.close >= b.high and r["chg"] > .095: r["why"] = "limit up"; continue
        j = i + hold; f = 1.0; div = 0.0
        while j < len(sess):
            x = g.loc[sess[j]] if sess[j] in g.index else None
            if x is not None and x.volume > 0:
                dn = x.close / x.prev - 1
                if not (x.close <= x.low and dn < -.065 and not x.get("bid_vol", 0) > 0): break
            j += 1
        else: r["why"] = "not sold yet"; continue
        # corporate actions between the two closes: exchange reference price against the last close
        w = g.loc[sess[i + 1]:sess[j]]; pc = b.close; q = 1.0
        for z in w.itertuples():
            if z.prev > 0 and z.Index >= CUT and abs(z.prev / pc - 1) > 1e-6: q *= pc / z.prev
            if z.close > 0: pc = z.close
            if z.Index < CUT and z.dividend > 0: div += .9 * z.dividend
        s = x.close * q; cost_b = b.close + tick(b.close, day); get_s = x.close - tick(x.close, sess[j])
        r.update(sell=sess[j], spx=x.close, q=q, gross=(s + div) / b.close - 1, cb=cost_b * (1 + BUY), cs=(get_s * q + div) , why="ok"); r["ret"] = r["cs"] * 1.0 * (1 - SELL) / r["cb"] - 1
    return pd.DataFrame(out)


def book(t, eq0=100e6, cap=.34, part=.05, mult=1.0):
    """Review by review: weight min(cap, 1/n), whole lots, part of 20-day value. Returns one row per review."""
    eq = eq0; rows = []; t = t[t.why == "ok"]
    for day, g in t.groupby("buy"):
        w = min(cap, 1 / len(g)); pnl = used = 0
        for x in g.itertuples():
            lots = np.floor(min(w * eq, part * x.adv) / (x.cb * 100)); m = lots * 100 * x.cb; used += m; pnl += m * x.ret
        rows.append(dict(buy=day, sell=g.sell.max(), n=len(g), used=used / eq, ret=pnl / eq)); eq += pnl
    return pd.DataFrame(rows)


def sessions(px_all=None):
    o = pd.concat([pd.read_parquet(f, columns=["date"]) for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet")))] + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=["date"])]).date
    p = pd.read_parquet(RES / "round14/w1_idx_bear/cache/panel.parquet", columns=["day", "volume"], filters=[("day", "<", CUT), ("day", ">=", pd.Timestamp("2006-06-01"))])
    n = (p.volume > 0).groupby(p.day).sum(); a = pd.DatetimeIndex(n.index[n >= 30]).astype("datetime64[ns]"); b = pd.DatetimeIndex(np.sort(pd.to_datetime(o).unique())).astype("datetime64[ns]")
    return a.append(b)


def stats(b, sess, y0="2015-01-01", y1="2026-12-21"):
    d = sess[(sess >= y0) & (sess <= y1)]; r = pd.Series(0.0, d); r = r.add(b.set_index("sell").ret, fill_value=0); e = (1 + r).cumprod(); yrs = (d[-1] - d[0]).days / 365.25
    return dict(cagr=round((e.iloc[-1] ** (1 / yrs) - 1) * 100, 2), sharpe=round(r.mean() / r.std() * 252 ** .5, 2), dd=round((1 - e / e.cummax().clip(lower=1)).max() * 100, 1),
                years=((1 + r).groupby(r.index.year).prod() * 100 - 100).round(1).to_dict()), r


if __name__ == "__main__":
    ev = events(); ev.to_csv(ME / "events.csv", index=False); print("reviews", ev.review.nunique(), "sell events", int(ev.sell.sum()), "unmapped", ev[ev.code.str.startswith("?")][["review", "code", "sell"]].values.tolist())
    codes = sorted(set(ev.code[ev.sell]) | {"BJBR", "BJTM"}); px = prices([c for c in codes if c[0] != "?"]); px.to_parquet(ME / "px.parquet"); S = sessions(); pd.Series(S).to_frame("d").to_parquet(ME / "sess.parquet")
    t = trades(ev, px, sess=S); t.to_csv(ME / "trades_h1_20bn.csv", index=False); print(t.why.value_counts().to_dict()); k = t[t.why == "ok"]
    print(k[["buy", "code", "std", "adv", "px", "chg", "sell", "spx", "q", "gross", "ret"]].assign(adv=(k.adv / 1e9).round(0), chg=k.chg.round(3), gross=k.gross.round(4), ret=k.ret.round(4)).to_string(index=False))
    b = book(t); print(b.to_string()); print(stats(b, S)[0])
