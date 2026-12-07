"""Step 2: design run (announcements before 2025-01-01 only). 18 pre-declared versions, nothing else.

Grid (written to design_grid.json before any price is read):
  group  : spot (spot delisting notices), perp (perp delisting: Futures notices + perp clauses inside spot notices),
           pooled (tags + spot + perp; one trade per coin and time, one open short per coin)
  hold   : 24 h, 72 h, 168 h (each ends early if the perp stops trading)
  stop   : none, 2 x ATR24 above the entry open
The tag-only set (16 trades on 6 days before the cut) and the spot-only set (13 trades on 8 days) cannot reach the
gate's 30 trades on 15 days, known from events.csv before prices were read. The grid keeps spot (for the neighbour
check) and drops tag-only as a version; tags appear only as a breakdown row inside the pooled versions.

Metric: no-stop versions -> net result in % of position; stop versions -> R (risk = 2 x ATR24 / entry open).
Controls: (1) same coin, random entry hour in [t - 30 d - hold, t - hold] (no overlap with the announcement), 200 draws;
          "any day": same coin, any design hour outside its event windows, 200 draws;
          (2) same entry hour, unnamed perps in the same 30-day quote-volume decile (live perps with >= 30 days of bars),
              excluding every coin named in any event from t - 30 d to t + 7 d; control value = mean over the decile.
Leak check: the same trades entered one bar early (open of the bar that holds the announcement).
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib

GROUPS = ["spot", "perp", "pooled"]
HOLDS = [24, 72, 168]
STOPS = [False, True]
KS = [1.0, 2.0]
N_DRAWS = 200
RNG = np.random.default_rng(7)
OUT = lib.OUT


def versions():
    return [dict(group=g, hold=h, stop=s, name=f"{g}-{h}h-{'stop' if s else 'nostop'}") for g in GROUPS for h in HOLDS for s in STOPS]


def load_events(holdout=False):
    e = pd.read_csv(OUT / "events.csv", parse_dates=["t", "eff", "entry", "day"])
    e = e[e.tradable].copy()
    e = e[e.t >= lib.CUT] if holdout else e[e.t < lib.CUT]
    if not holdout:
        assert (e.t < lib.CUT).all()
    return e


def all_named(holdout=False):
    e = pd.read_csv(OUT / "events.csv", parse_dates=["t"])
    return e[e.perp.notna()][["t", "perp"]]


# ── universe pass: every live perp at every announcement time (control 2 and the event trades themselves) ──
def _universe_chunk(args):
    syms, anns, holdout, *hs = args
    holds, stops = hs if hs else (HOLDS, STOPS)
    rows = []
    for s in syms:
        b = lib.load_bars(s, holdout)
        if b is None:
            continue
        cn = lib.Coin(s, b, lib.load_funding(s, holdout))
        for t in anns:
            e = lib.entry_hour(t)
            if not cn.live(t, e, min_days=0):
                continue
            base = dict(sym=s, t=t, vol30=cn.vol30(t), age_ok=cn.live(t, e, min_days=30))
            for h in holds:
                for st in stops:
                    for k in KS:
                        r = lib.short_trade(cn, t, e, h, st, k)
                        if r is not None:
                            rows.append({**base, "hold": h, "stop": st, "k": k, "ret": r["ret"], "R": r["R"],
                                         "reason": r["reason"], "held_h": r["held_h"], "gross": r["gross"], "fund": r["fund"],
                                         "risk": r["risk"], "exit": r["exit"]})
    return rows


def universe(anns, holdout=False, workers=3, holds=None, stops=None):
    syms = lib.all_perps()
    chunks = [(syms[i::workers * 4], anns, holdout, holds or HOLDS, stops or STOPS) for i in range(workers * 4)]
    rows = []
    with ProcessPoolExecutor(workers) as ex:
        for r in ex.map(_universe_chunk, chunks):
            rows += r
    return pd.DataFrame(rows)


# ── event coins: leak check and the two same-coin controls ──
def _coin_controls(args):
    sym, evs, holdout, seed, *hs = args
    holds, stops = hs if hs else (HOLDS, STOPS)
    rng = np.random.default_rng(seed)
    b = lib.load_bars(sym, holdout)
    cn = lib.Coin(sym, b, lib.load_funding(sym, holdout))
    hours = b.index
    rows = []
    for t in evs:
        for h in holds:
            # leak: enter at the open of the bar holding the announcement (one bar too early)
            for st in stops:
                r = lib.short_trade(cn, t, t.floor("h"), h, st, 1.0)
                if r is not None:
                    rows.append(dict(sym=sym, t=t, hold=h, stop=st, k=1.0, kind="leak", draw=-1, ret=r["ret"], R=r["R"]))
            # control 1: random hour in [t - 30 d - hold, t - hold]
            lo, hi = t - pd.Timedelta(days=30) - pd.Timedelta(hours=h), t - pd.Timedelta(hours=h)
            pool1 = hours[(hours >= lo) & (hours <= hi)]
            # any day: any design hour of this coin outside [t_ev - 30 d - hold, t_ev + 30 d] of all its events
            ok = np.ones(len(hours), bool)
            for te in evs:
                ok &= ~((hours >= te - pd.Timedelta(days=30) - pd.Timedelta(hours=h)) & (hours <= te + pd.Timedelta(days=30)))
            end = (lib.CUT if not holdout else lib.BAR_END_ALL) - pd.Timedelta(hours=h)
            pool2 = hours[ok & (hours < end)][25:]
            for kind, pool in (("c1", pool1), ("anyday", pool2)):
                if len(pool) == 0:
                    continue
                draws = rng.choice(len(pool), N_DRAWS, replace=True)
                for d, j in enumerate(draws):
                    e = pool[j]
                    for st in stops:
                        for k in KS:
                            r = lib.short_trade(cn, e, e, h, st, k, atr_ref=e)
                            if r is not None:
                                rows.append(dict(sym=sym, t=t, hold=h, stop=st, k=k, kind=kind, draw=d, ret=r["ret"], R=r["R"]))
    return rows


def coin_controls(ev, holdout=False, workers=3, holds=None, stops=None):
    by = ev.groupby("perp").t.apply(lambda s: sorted(set(s))).to_dict()
    args = [(s, ts, holdout, 1000 + i, holds or HOLDS, stops or STOPS) for i, (s, ts) in enumerate(sorted(by.items()))]
    rows = []
    with ProcessPoolExecutor(workers) as ex:
        for r in ex.map(_coin_controls, args):
            rows += r
    return pd.DataFrame(rows)


# ── selection of trades per version ──
def select(ev, uni, v):
    g = {"spot": ["spot_delist"], "perp": ["perp_delist"], "pooled": ["spot_delist", "perp_delist", "tag"]}[v["group"]]
    e = ev[ev.type.isin(g)].sort_values(["t", "type"])
    u = uni[(uni.hold == v["hold"]) & (uni.stop == v["stop"])]
    u1 = u[u.k == 1.0].set_index(["sym", "t"])
    u2 = u[u.k == 2.0].set_index(["sym", "t"])
    rows, busy = [], {}
    for _, r in e.drop_duplicates(["perp", "t"]).sort_values("t").iterrows():
        key = (r.perp, r.t)
        if key not in u1.index:
            continue  # no ATR (fewer than 25 bars) or entry bar missing
        if busy.get(r.perp) is not None and r.t < busy[r.perp]:
            continue  # one open short per coin
        a, b = u1.loc[key], u2.loc[key]
        types = ",".join(sorted(e[(e.perp == r.perp) & (e.t == r.t)].type.unique()))
        rows.append(dict(sym=r.perp, t=r.t, day=r.t.floor("D"), types=types, ret=a.ret, R=a.R, ret2=b.ret, R2=b.R,
                         reason=a.reason, held_h=a.held_h, gross=a.gross, fund=a.fund, risk=a.risk, exit=a.exit))
        busy[r.perp] = a.exit
    return pd.DataFrame(rows)


def ctrl2(tr, uni, v, named):
    """Per trade: mean metric of unnamed perps in the same 30-day volume decile at the same announcement time."""
    u = uni[(uni.hold == v["hold"]) & (uni.stop == v["stop"]) & uni.age_ok]
    out = []
    for _, r in tr.iterrows():
        at = u[u.t == r.t]
        a1 = at[at.k == 1.0].copy()
        a1["dec"] = pd.qcut(a1.vol30.rank(method="first"), 10, labels=False)
        mine = a1[a1.sym == r.sym]
        if mine.empty:
            out.append((np.nan, np.nan, np.nan, np.nan, 0)); continue
        bad = set(named[(named.t >= r.t - pd.Timedelta(days=30)) & (named.t <= r.t + pd.Timedelta(days=7))].perp)
        peers = a1[(a1.dec == mine.dec.iloc[0]) & ~a1.sym.isin(bad)]
        p2 = at[(at.k == 2.0) & at.sym.isin(peers.sym)]
        out.append((peers.ret.mean(), peers.R.mean(), p2.ret.mean(), p2.R.mean(), len(peers)))
    c = pd.DataFrame(out, columns=["c2_ret", "c2_R", "c2_ret2", "c2_R2", "c2_n"], index=tr.index)
    return pd.concat([tr, c], axis=1)


# ── statistics ──
def day_t(x, day):
    m = pd.Series(np.asarray(x, float), index=np.asarray(day)).dropna().groupby(level=0).mean()
    if len(m) < 3 or m.std(ddof=1) == 0:
        return np.nan, len(m)
    return float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))), len(m)


def demo(tr, stop, risk_pct=0.005, eq0=100_000.0):
    """0.5% of equity at the stop (stop versions) or 0.5% of equity as notional (no-stop versions). Realised equity."""
    tr = tr.sort_values("t")
    events = sorted([(r.t, 0, i) for i, r in tr.iterrows()] + [(r.exit, 1, i) for i, r in tr.iterrows()], key=lambda x: (x[0], -x[1]))
    eq, size, path = eq0, {}, []
    for when, kind, i in events:
        r = tr.loc[i]
        if kind == 0:
            size[i] = eq * risk_pct / r.risk if stop else eq * risk_pct
        else:
            eq += size[i] * r.ret
            path.append((when, eq))
    p = pd.Series([x[1] for x in path], index=pd.DatetimeIndex([x[0] for x in path]))
    dd = float((p / p.cummax().clip(lower=eq0) - 1).min()) if len(p) else 0.0
    m = p.resample("ME").last().ffill()
    mret = m.pct_change()
    if len(m):
        mret.iloc[0] = m.iloc[0] / eq0 - 1
    return dict(final_pct=100 * (eq / eq0 - 1), max_dd_pct=100 * min(dd, 0.0), worst_month_pct=100 * float(mret.min()) if len(mret) else 0.0,
                max_notional_pct=100 * max(size.values()) / eq0 if size else 0.0)


def stats(tr, v, cc):
    m, m2 = ("R", "R2") if v["stop"] else ("ret", "ret2")
    x = tr[m]
    wins, losses = x[x > 0], x[x <= 0]
    aw, al = wins.mean() if len(wins) else 0.0, -losses.mean() if len(losses) else 0.0
    t1, nd = day_t(x, tr.day)
    t2, _ = day_t(tr[m2], tr.day)
    span = (tr.t.max() - tr.t.min()).days / 365.25 if len(tr) > 1 else np.nan
    coin_mean = tr.groupby("sym")[m].mean().sort_values(ascending=False)
    drop_c = coin_mean.index[:int(np.ceil(0.05 * len(coin_mean)))]
    day_mean = tr.groupby("day")[m].mean().sort_values(ascending=False)
    s = dict(version=v["name"], metric="R" if v["stop"] else "%pos", trades=len(tr), days=nd, coins=tr.sym.nunique(),
             win=100 * (x > 0).mean(), be_win=100 * al / (aw + al) if aw + al > 0 else np.nan,
             avg=x.mean() * (1 if v["stop"] else 100), avg2=tr[m2].mean() * (1 if v["stop"] else 100),
             pf=wins.sum() / -losses.sum() if len(losses) and losses.sum() < 0 else np.inf, t=t1, t2=t2,
             per_year=len(tr) / span if span and span > 0 else np.nan, med_hold_h=tr.held_h.median(),
             avg_win_pct=100 * tr.ret[tr.ret > 0].mean(), avg_gross_pct=100 * tr.gross.mean(), avg_fund_pct=100 * tr.fund.mean(),
             no_best5pc_coins=x[~tr.sym.isin(drop_c)].mean() * (1 if v["stop"] else 100),
             no_best5_days=x[~tr.day.isin(day_mean.index[:5])].mean() * (1 if v["stop"] else 100))
    # control 2
    c2 = tr[f"c2_{m}"]
    ok = c2.notna()
    s["c2_avg"] = c2.mean() * (1 if v["stop"] else 100)
    s["c2_margin"] = (x[ok] - c2[ok]).mean() * (1 if v["stop"] else 100)
    s["c2_margin_t"], _ = day_t((x - c2)[ok], tr.day[ok])
    s["c2_matched"] = int(ok.sum())
    # control 1 and any day (draw means), and the leak check
    for kind in ("c1", "anyday"):
        c = cc[(cc.kind == kind) & (cc.hold == v["hold"]) & (cc.stop == v["stop"]) & (cc.k == 1.0)]
        c = c.merge(tr[["sym", "t", "day", m]].rename(columns={m: "ev"}), on=["sym", "t"])
        dm = c.groupby("draw")[m].mean()
        s[f"{kind}_avg"] = dm.mean() * (1 if v["stop"] else 100)
        s[f"{kind}_p"] = float((dm >= x.mean()).mean()) if len(dm) else np.nan
        per = c.groupby(["sym", "t", "day"]).agg(ev=("ev", "first"), cm=(m, "mean")).reset_index()
        s[f"{kind}_margin_t"], _ = day_t(per.ev - per.cm, per.day)
    lk = cc[(cc.kind == "leak") & (cc.hold == v["hold"]) & (cc.stop == v["stop"])].merge(tr[["sym", "t"]], on=["sym", "t"])
    s["leak_avg"] = lk[m].mean() * (1 if v["stop"] else 100)
    s.update(demo(tr, v["stop"]))
    return s


def gate(s, stop):
    need = 0.15 if stop else 1.0
    checks = dict(n=s["trades"] >= 30, days=s["days"] >= 15, avg=s["avg"] >= need, avg2=s["avg2"] > 0, t=s["t"] >= 2.5,
                  c2=s["c2_margin_t"] >= 2.0 and s["c2_margin"] > 0, c1=s["avg"] > s["c1_avg"] and s["c1_p"] < 0.05)
    return all(checks.values()), [k for k, ok in checks.items() if not ok]


def main():
    t0 = time.time()
    grid = versions()
    gf = OUT / "design_grid.json"
    if not gf.exists():
        gf.write_text(json.dumps(dict(written=pd.Timestamp.now(tz="UTC").isoformat(), versions=grid), indent=1))
    ev = load_events()
    anns = sorted(set(ev.t))
    print("design events", len(ev), "announcement times", len(anns), "days", ev.day.nunique())
    uf, cf = OUT / "design_universe.parquet", OUT / "design_coin_controls.parquet"
    if uf.exists():
        uni = pd.read_parquet(uf)
    else:
        uni = universe(anns); uni.to_parquet(uf)
    print("universe rows", len(uni), f"{time.time() - t0:.0f}s")
    if cf.exists():
        cc = pd.read_parquet(cf)
    else:
        cc = coin_controls(ev); cc.to_parquet(cf)
    print("coin control rows", len(cc), f"{time.time() - t0:.0f}s")
    named = all_named()
    res, trades = [], []
    for v in grid:
        tr = select(ev, uni, v)
        tr = ctrl2(tr, uni, v, named)
        s = stats(tr, v, cc)
        s["pass"], s["fails"] = gate(s, v["stop"])
        res.append(s)
        trades.append(tr.assign(version=v["name"]))
    R = pd.DataFrame(res)
    R.to_csv(OUT / "design_results.csv", index=False)
    pd.concat(trades).to_csv(OUT / "design_trades.csv", index=False)
    print(f"done {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
