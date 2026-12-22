"""IDX event-study kit on the exchange's own daily summaries (2021-11-23 on, delisted names included).
Entry = next session's open after the news time (news after 08:45 WIB counts for the next session), plus one tick. No fill when the open is at
the upper limit all day or the stock does not trade. Exit = close k sessions later less one tick; a day locked at the lower limit or without trade pushes the exit on."""
import pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; ROOT = H.parents[3]; BUY, SELL = .0015, .0025

def tick(p):
    p = np.asarray(p, float); return np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25).astype(float)

def load():
    """Lab idx52w's panel: exchange summaries from 2020-01-02 (dead names in), total-return prices, Yahoo opens where the exchange prints open = 0
    (83% of stock-days before 2024-11). A day with no known open anywhere is filled at that day's CLOSE, never at the previous close."""
    p = pd.read_pickle(H.parent / "idx52w/data/panel.pkl"); p = {k: v[v.index >= "2020-01-02"].astype("float64") for k, v in p.items() if k in "OHLCRV"}
    p = {k: v.rename(columns=lambda c: c.replace("IDX:", "")).loc[:, lambda d: d.columns.str.len() == 4] for k, v in p.items()}; keep = (p["V"].fillna(0) > 0).sum(axis=1) > 100; p = {k: v[keep] for k, v in p.items()}
    x = pd.concat([pd.read_parquet(f, columns=["date", "code", "prev", "open", "listed"]) for f in sorted((H.parents[1] / "round18/idx_new/cache").glob("ss_2*.parquet"))] + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=["date", "code", "prev", "open", "listed"])])
    x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); x = x.drop_duplicates(["date", "code"], keep="last"); w = {c: x.pivot(index="date", columns="code", values=c).astype("float64").reindex(index=p["C"].index, columns=p["C"].columns) for c in ("prev", "open", "listed")}
    tr = (p["V"].fillna(0) > 0) & p["R"].notna(); adj = p["C"] / p["R"]; ref = w["prev"] * adj; m = dict(traded=tr, adj=adj.ffill(), R=p["R"], listed=w["listed"], prev=w["prev"])
    guess = ~(w["open"] > 0) & ((p["O"] / ref.clip(lower=p["L"], upper=p["H"]) - 1).abs() < 1e-5); m["unknown_open"] = guess & tr
    m["O"], m["C"], m["H"], m["L"] = p["O"].where(~guess, p["C"]).where(tr), p["C"].ffill(), p["H"].where(tr), p["L"].where(tr); one = p["H"] == p["L"]
    m["lock_up"] = tr & one & (p["H"] / ref > 1.05); m["lock_dn"] = tr & one & (p["L"] / ref < .935); m["value"] = p["R"] * p["V"]
    last = p["R"].ffill().shift(1); f = w["prev"].where(w["prev"] > 0) / last; m["fac"] = f.where((f - 1).abs() > 1e-4, 1.0).fillna(1.0)
    m["val20"] = m["value"].fillna(0).rolling(20, min_periods=1).median(); m["ret"] = m["C"].pct_change(fill_method=None); m["close"] = p["R"]
    # shortcut: exact ARA/ARB tables change by date; locked = one price all day, a weaker test that lets a few part-day locks fill
    m["mkt"] = m["ret"].clip(-.35, .35).where(m["val20"].shift(1) > 1e9).mean(axis=1).fillna(0); return m

def study(m, ev, ks=(1, 3, 5, 10, 20, 40), minval=1e9, side_open=True, cost=True):
    """ev: DataFrame code, t (WIB timestamp of the news). Returns one row an event with net returns by horizon and the market's over the same days."""
    dates = m["C"].index; codes = {c: j for j, c in enumerate(m["C"].columns)}
    O, C, tr, lu, ld, val, adj = (m[k].values for k in ("O", "C", "traded", "lock_up", "lock_dn", "val20", "adj")); mk = np.concatenate([[1], np.cumprod(1 + m["mkt"].values)])
    rows = []
    for code, t in zip(ev.code, pd.to_datetime(ev.t)):
        j = codes.get(code); 
        if j is None: continue
        i = dates.searchsorted(t.normalize(), "left") if t.hour * 60 + t.minute < 525 and t.hour + t.minute > 0 else dates.searchsorted(t.normalize(), "right")
        if i >= len(dates) or i < 1 or not np.isfinite(val[i - 1, j]) or val[i - 1, j] < minval: continue
        if not tr[i, j] or lu[i, j]: rows.append(dict(code=code, t=t, i=i, fill=False)); continue
        e = O[i, j]; tk = tick(e / adj[i, j]) * adj[i, j]; e2 = (e + tk) * (1 + BUY) if cost else e
        r = dict(code=code, t=t, i=i, fill=True, d=dates[i], pre5=C[i - 1, j] / C[max(i - 6, 0), j] - 1, pre20=C[i - 1, j] / C[max(i - 21, 0), j] - 1, gap=e / C[i - 1, j] - 1, val=val[i - 1, j])
        for k in ks:
            q = i + k - 1
            if q >= len(dates): r[f"r{k}"] = r[f"m{k}"] = np.nan; continue
            while q < len(dates) - 1 and (not tr[q, j] or ld[q, j]) and q < i + k + 60: q += 1
            x = C[q, j]; x2 = (x - tick(x / adj[q, j]) * adj[q, j]) * (1 - SELL) if cost else x
            r[f"r{k}"] = x2 / e2 - 1; r[f"m{k}"] = mk[q + 1] / mk[i] - 1
        rows.append(r)
    return pd.DataFrame(rows)

def show(name, s, ks=(1, 3, 5, 10, 20, 40)):
    if not len(s) or not s.fill.any(): print(name, "no events"); return
    f = s[s.fill]; g = f.groupby("d")
    p = [f"{name[:34]:34s} n{len(f):4d} days{f.d.nunique():4d} nofill{(~s.fill).sum():3d}"]
    for k in ks:
        r = f[f"r{k}"].dropna(); ex = (f[f"r{k}"] - f[f"m{k}"]).dropna(); dd = ex.groupby(f.d).mean(); t = dd.mean() / dd.std() * len(dd) ** .5 if len(dd) > 2 else np.nan
        p.append(f"{k}d {r.mean()*100:+.1f}/{ex.mean()*100:+.1f}/{r.median()*100:+.1f} t{t:.1f}")
    print(" | ".join(p))

def load_long(end="2021-11-23"):
    """Yahoo panel 2004-2021 (split-adjusted, mostly names still listed when it was fetched: flatters any long)."""
    x = pd.read_parquet(ROOT / "scripts/research/round14/w1_idx_bear/cache/panel.parquet"); x["day"] = pd.to_datetime(x.day).astype("datetime64[ns]"); x = x[(x.day < end) & (x.day > "2006")]
    x["sym"] = x.sym.str.replace("IDX:", ""); m = {c: x.pivot_table(index="day", columns="sym", values=c, aggfunc="last").astype("float64") for c in ["open", "high", "low", "close", "volume"]}
    m = {k: v[(m["volume"].fillna(0) > 0).sum(axis=1) > 50] for k, v in m.items()}; tr = m["volume"].fillna(0) > 0
    m["traded"], m["C"], m["O"], m["H"], m["L"] = tr, m["close"].ffill(), m["open"].where(tr & (m["open"] > 0)), m["high"].where(tr), m["low"].where(tr); m["adj"] = m["C"] * 0 + 1
    m["value"] = m["close"] * m["volume"]; pv = m["C"].shift(1); m["prev"] = pv
    m["lock_up"] = tr & (m["high"] == m["low"]) & (m["high"] / pv > 1.05); m["lock_dn"] = tr & (m["high"] == m["low"]) & (m["low"] / pv < .935)
    m["val20"] = m["value"].fillna(0).rolling(20, min_periods=1).median(); m["ret"] = m["C"].pct_change(fill_method=None)
    m["mkt"] = m["ret"].clip(-.35, .35).where(m["val20"].shift(1) > 1e9).mean(axis=1).fillna(0); return m

def book(m, ev, hold=60, slots=20, minval=1e9, delay=0, trail=None, size=None, gate=None, cost=1.0, maxval=None):
    """Daily-marked cash book: buy next open (plus `delay` sessions), 1/slots of equity each, sell at the close after `hold` sessions or, with `trail`, at the open
    after a close `trail` under the highest close since entry. First come first served; no cash, no trade. Returns daily returns and the trades."""
    D = m["C"].index; cols = {c: j for j, c in enumerate(m["C"].columns)}; O, C, tr, lu, ld, V, A = (m[k].values for k in ("O", "C", "traded", "lock_up", "lock_dn", "val20", "adj"))
    due = {}
    for code, t in zip(ev.code, pd.to_datetime(ev.t)):
        if code not in cols: continue
        i = D.searchsorted(t.normalize(), "left") if 0 < t.hour * 60 + t.minute < 525 else D.searchsorted(t.normalize(), "right")
        if i + delay < len(D) and i > 0: due.setdefault(i + delay, []).append(cols[code])
    cash, pos, eq, trades = 1.0, {}, [1.0], []; first = min(due) if due else 0; names = list(m["C"].columns)
    tk = lambda p, a: tick(p / a) * a * cost
    for i in range(first, len(D)):
        for j in list(pos):                                                        # exits decided at yesterday's close
            p = pos[j]
            if p["out"] and tr[i, j] and not ld[i, j]:
                x = (O[i, j] - tk(O[i, j], A[i, j])) * (1 - SELL * cost); cash += p["n"] * x; trades.append((names[j], D[p["i"]], D[i], x / p["px"] - 1)); del pos[j]
        for j in due.get(i, []):
            if j in pos or not tr[i, j] or lu[i, j] or not V[i - 1, j] >= minval or len(pos) >= slots or (maxval and V[i - 1, j] > maxval) or (gate is not None and not gate[i - 1]): continue
            px = (O[i, j] + tk(O[i, j], A[i, j])) * (1 + BUY * cost); w = min(eq[-1] / slots, cash, V[i - 1, j] * .05 / 1e8)     # Rp 100m account, 5% of median daily value
            if w <= 0: continue
            pos[j] = dict(n=w / px, px=px, i=i, hi=px, out=False); cash -= w
        for j, p in pos.items():
            p["hi"] = max(p["hi"], C[i, j]); p["out"] = p["out"] or i - p["i"] >= hold - 1 or (trail is not None and C[i, j] < p["hi"] * (1 - trail))
        eq.append(cash + sum(p["n"] * C[i, j] for j, p in pos.items()))
    r = pd.Series(np.array(eq[1:]) / np.array(eq[:-1]) - 1, index=D[first:]); return r, pd.DataFrame(trades, columns=["code", "in", "out", "ret"])

def stat(r, per=244):
    e = (1 + r).cumprod(); y = len(r) / per; return dict(cagr=round(float(e.iloc[-1] ** (1 / y) - 1) * 100, 1), sharpe=round(r.mean() / r.std() * per ** .5, 2), dd=round((1 - e / e.cummax()).max() * 100, 1), years=((1 + r).groupby(r.index.year).prod().sub(1) * 100).round(1).to_dict())
