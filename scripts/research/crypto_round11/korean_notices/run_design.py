"""Step 3: design run (notices before 2024-07-01 only). The 11 versions of predeclared.md, nothing else.

Writes design_results.json, design_table.md, design_trades.csv, design_path.csv (the -24 h to +7 d path, K1).
Functions take holdout=True for the one look (run_holdout.py), same code path.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import knlib as L  # noqa: E402

sys.path.insert(0, str(HERE.parents[1].parent / "crypto_round10" / "event_shorts"))
import design as r10d  # noqa: E402  (day_t, demo)

OUT = L.OUT
N_DRAWS = 200
KS = (1.0, 2.0)
VERSIONS = [
    dict(id="L1", types=["LIST_KRW"], off=0, hold=24, stop="atr"),
    dict(id="L2", types=["LIST_KRW"], off=0, hold=72, stop="atr"),
    dict(id="L3", types=["LIST_KRW"], off=0, hold=168, stop="atr"),
    dict(id="L4", types=["LIST_KRW"], off=0, hold=168, stop="liq"),
    dict(id="L5", types=["LIST_KRW"], off=0, hold=24, stop="liq"),
    dict(id="L6", types=["LIST_KRW"], off=3, hold=168, stop="liq"),
    dict(id="L7", types=["LIST_KRW"], off=24, hold=168, stop="liq"),
    dict(id="L8", types=["LIST_NONKRW"], off=0, hold=168, stop="liq"),
    dict(id="C1", types=["CAUTION"], off=0, hold=72, stop="atr"),
    dict(id="C2", types=["CAUTION"], off=0, hold=168, stop="liq"),
    dict(id="D1", types=["DELIST"], off=0, hold=72, stop="atr"),
]
for v in VERSIONS:
    v["slip"] = L.SLIP_NEWS if v["off"] == 0 else L.SLIP_ALT


def load_events(holdout: bool = False) -> pd.DataFrame:
    e = pd.read_csv(OUT / "events.csv", parse_dates=["t"])
    e = e[e.perp_exists & e.ticker.notna()].copy()
    e = e[(e.t >= L.CUT) & (e.t < L.BAR_END_ALL)] if holdout else e[e.t < L.CUT]
    if not holdout:
        assert (e.t < L.CUT).all()
    e["day"] = e.t.dt.floor("D")
    return e.sort_values(["t", "perp"]).reset_index(drop=True)


def named() -> pd.DataFrame:
    e = pd.read_csv(OUT / "events.csv", parse_dates=["t"])
    return e[e.perp.notna()][["t", "perp"]]


def entry_of(t: pd.Timestamp, v: dict) -> pd.Timestamp:
    return L.entry_hour(t) + pd.Timedelta(hours=v["off"])


def _sim(cn, t, v, k, holdout, **kw):
    return L.short(cn, t, entry_of(t, v), v["hold"], v["stop"], v["slip"], k,
                   data_end=L.BAR_END_ALL if holdout else L.BAR_END_DESIGN, **kw)


# ── universe pass: every live perp (>= 30 days of bars) at every event time of every version (volume control) ──
def _universe_chunk(args):
    syms, jobs, holdout = args
    rows = []
    for s in syms:
        b = L.load_bars(s, holdout)
        if b is None:
            continue
        cn = L.Coin(s, b, L.load_funding(s, holdout))
        for vid, t in jobs:
            v = VID[vid]
            if not cn.live(t, entry_of(t, v), min_days=30):
                continue
            vol = cn.vol30(t)
            for k in KS:
                r = _sim(cn, t, v, k, holdout)
                if r is not None:
                    rows.append(dict(sym=s, t=t, vid=vid, k=k, ret=r["ret"], R=r["R"], vol30=vol))
    return rows


def universe(ev, versions, holdout=False, workers=4):
    jobs = sorted({(v["id"], t) for v in versions for t in ev[ev.type.isin(v["types"])].t})
    syms = L.all_perps()
    chunks = [(syms[i::workers * 4], jobs, holdout) for i in range(workers * 4)]
    rows = []
    with ProcessPoolExecutor(workers) as ex:
        for r in ex.map(_universe_chunk, chunks):
            rows += r
    return pd.DataFrame(rows)


# ── event trades, leak check and the same-coin random-day control ──
def _coin_pass(args):
    sym, evs, versions, holdout, seed = args
    rng = np.random.default_rng(seed)
    b = L.load_bars(sym, holdout)
    cn = L.Coin(sym, b, L.load_funding(sym, holdout))
    hours = b.index
    lo = L.CUT if holdout else hours[0]
    hi = L.BAR_END_ALL if holdout else L.CUT
    trades, ctrl = [], []
    for v in versions:
        mine = sorted(t for t, ty in evs if ty in v["types"])
        if not mine:
            continue
        for t in mine:
            out = {}
            for k in KS:
                out[k] = _sim(cn, t, v, k, holdout)
            lk = _sim(cn, t, v, 1.0, holdout, leak=True)
            if out[1.0] is None:
                continue
            a, z = out[1.0], out[2.0]
            trades.append(dict(vid=v["id"], sym=sym, t=t, entry=a["entry"], exit=a["exit"], reason=a["reason"],
                               ret=a["ret"], R=a["R"], ret2=z["ret"], R2=z["R"], gross=a["gross"], fund=a["fund"],
                               risk=a["risk"], held_h=a["held_h"], mae=a["mae"], leak_ret=lk["ret"], leak_R=lk["R"],
                               vol30=cn.vol30(t), age_days=(t - hours[0]).total_seconds() / 86400))
        # random day on the same coin: outside [t - 30 d - hold, t + 30 d] of all its events of this version's types
        hh = pd.Timedelta(hours=v["hold"] + v["off"] + 1)
        ok = (hours >= lo + pd.Timedelta(days=2)) & (hours < hi - hh)
        for te in mine:
            ok &= ~((hours >= te - pd.Timedelta(days=30) - hh) & (hours <= te + pd.Timedelta(days=30)))
        pool = hours[ok]
        if len(pool) == 0:
            continue
        for d, j in enumerate(rng.choice(len(pool), N_DRAWS, replace=True)):
            e = pool[j]
            for k in KS:
                r = L.short(cn, e, e, v["hold"], v["stop"], v["slip"], k, atr_ref=e,
                            data_end=L.BAR_END_ALL if holdout else L.BAR_END_DESIGN)
                if r is not None:
                    ctrl.append(dict(vid=v["id"], sym=sym, draw=d, k=k, ret=r["ret"], R=r["R"]))
    return trades, ctrl


def coin_pass(ev, versions, holdout=False, workers=4):
    by = ev.groupby("perp").apply(lambda g: list(zip(g.t, g.type)), include_groups=False).to_dict()
    args = [(s, evs, versions, holdout, 1000 + i) for i, (s, evs) in enumerate(sorted(by.items()))]
    tr, cc = [], []
    with ProcessPoolExecutor(workers) as ex:
        for a, b in ex.map(_coin_pass, args):
            tr += a
            cc += b
    return pd.DataFrame(tr), pd.DataFrame(cc)


def select(tr: pd.DataFrame, vid: str) -> pd.DataFrame:
    """One open short per coin: a coin's next event is skipped while its previous short is open."""
    x = tr[tr.vid == vid].sort_values(["t", "sym"])
    keep, busy = [], {}
    for i, r in x.iterrows():
        if r.sym in busy and r.t < busy[r.sym]:
            continue
        keep.append(i)
        busy[r.sym] = r.exit
    x = x.loc[keep].copy()
    x["day"] = x.t.dt.floor("D")
    x["year"] = x.t.dt.year
    return x


def vol_control(x: pd.DataFrame, uni: pd.DataFrame, nm: pd.DataFrame, vid: str) -> pd.DataFrame:
    """Per trade: mean result of unnamed live perps in the event coin's 30-day volume decile at the same time."""
    u = uni[uni.vid == vid]
    out = []
    for _, r in x.iterrows():
        at = u[u.t == r.t]
        bad = set(nm[(nm.t >= r.t - pd.Timedelta(days=30)) & (nm.t <= r.t + pd.Timedelta(days=7))].perp) | {r.sym}
        p1 = at[(at.k == 1.0) & ~at.sym.isin(bad)]
        if len(p1) < 20:
            out.append((np.nan,) * 4 + (0,))
            continue
        edges = np.quantile(p1.vol30, np.linspace(0, 1, 11)[1:-1])
        dec = np.searchsorted(edges, p1.vol30.to_numpy())
        mine = np.searchsorted(edges, r.vol30)
        peers = p1[dec == mine]
        p2 = at[(at.k == 2.0) & at.sym.isin(peers.sym)]
        out.append((peers.ret.mean(), peers.R.mean(), p2.ret.mean(), p2.R.mean(), len(peers)))
    c = pd.DataFrame(out, columns=["c_ret", "c_R", "c_ret2", "c_R2", "c_n"], index=x.index)
    return pd.concat([x, c], axis=1)


def stats(x: pd.DataFrame, cc: pd.DataFrame, v: dict) -> dict:
    stop = v["stop"] == "atr"
    m, m2, sc = ("R", "R2", 1.0) if stop else ("ret", "ret2", 100.0)
    s = dict(version=v["id"], types=",".join(v["types"]), entry=f"E{v['off']}", hold_h=v["hold"], stop=v["stop"],
             slip_bps=v["slip"] * 1e4, metric="R" if stop else "% of position", trades=len(x))
    if len(x) < 3:
        return s
    y = x[m]
    w, lo = y[y > 0], y[y <= 0]
    aw, al = (w.mean() if len(w) else 0.0), (-lo.mean() if len(lo) else 0.0)
    t1, nd = r10d.day_t(y, x.day)
    span = max((x.t.max() - x.t.min()).days / 365.25, 1e-9)
    coin_m = x.groupby("sym")[m].sum().sort_values(ascending=False)
    day_m = x.groupby("day")[m].sum().sort_values(ascending=False)
    s.update(days=nd, coins=int(x.sym.nunique()), win=100 * float((y > 0).mean()),
             be_win=100 * al / (aw + al) if aw + al > 0 else np.nan, avg=float(y.mean() * sc), avg2=float(x[m2].mean() * sc),
             median=float(y.median() * sc), pf=float(w.sum() / -lo.sum()) if lo.sum() < 0 else np.inf, t=t1,
             t2=r10d.day_t(x[m2], x.day)[0], per_year=len(x) / span,
             no_best5_days=float(y[~x.day.isin(day_m.index[:5])].mean() * sc),
             no_best10_coins=float(y[~x.sym.isin(coin_m.index[:10])].mean() * sc),
             avg_gross_pct=100 * float(x.gross.mean()), median_gross_pct=100 * float(x.gross.median()),
             avg_fund_pct=100 * float(x.fund.mean()), fund_min_pct=100 * float(x.fund.min()), fund_max_pct=100 * float(x.fund.max()),
             share_paying_funding=float((x.fund < 0).mean()),
             worst_pct=100 * float(x.ret.min()), worst_sym=str(x.loc[x.ret.idxmin(), "sym"]), max_adverse_pct=100 * float(x.mae.max()),
             reasons=x.reason.value_counts().to_dict(), median_risk_pct=100 * float(x.risk.median()),
             leak_avg=float(x[f"leak_{m}"].mean() * sc))
    s["leak_minus_honest"] = s["leak_avg"] - s["avg"]
    ok = x.c_ret.notna()
    cm = x[f"c_{m}"]
    s.update(ctrl_matched=int(ok.sum()), ctrl_avg=float(cm[ok].mean() * sc), ctrl_margin=float((y[ok] - cm[ok]).mean() * sc),
             ctrl_margin_t=r10d.day_t((y - cm)[ok], x.day[ok])[0])
    c = cc[(cc.vid == v["id"]) & (cc.k == 1.0) & cc.sym.isin(x.sym)] if len(cc) else cc
    if len(c):
        # weight draws like the trades: each trade's coin contributes its draws once per trade
        wts = x.sym.value_counts()
        c = c.assign(w=c.sym.map(wts))
        dm = c.groupby("draw").apply(lambda g: np.average(g[m], weights=g.w), include_groups=False)
        s.update(anyday_avg=float(dm.mean() * sc), anyday_p=float((dm >= y.mean()).mean()))
    s.update({f"demo_{k}": val for k, val in r10d.demo(x, stop).items()})
    s["by_year"] = {int(k): dict(n=int(len(g)), avg=float(g[m].mean() * sc), avg2=float(g[m2].mean() * sc),
                                 win=100 * float((g[m] > 0).mean())) for k, g in x.groupby("year")}
    s["by_age"] = {k: dict(n=int(len(g)), avg=float(g[m].mean() * sc), win=100 * float((g[m] > 0).mean()))
                   for k, g in x.groupby(np.where(x.age_days < 30, "perp<30d", "perp>=30d"))}
    return s


def gate(s: dict) -> tuple[bool, list[str]]:
    need = 0.15 if s["stop"] == "atr" else 1.0
    g = lambda k: s.get(k, np.nan)  # noqa: E731
    checks = dict(n=s["trades"] >= 100, days=g("days") >= 40, avg=g("avg") >= need, avg2=g("avg2") > 0, pf=g("pf") >= 1.3,
                  t=g("t") >= 2.5, no5days=g("no_best5_days") > 0, no10coins=g("no_best10_coins") > 0,
                  ctrl=g("ctrl_margin") > 0 and g("ctrl_margin_t") >= 2.0)
    return all(checks.values()), [k for k, ok in checks.items() if not ok]


def path(ev: pd.DataFrame, holdout: bool = False) -> pd.DataFrame:
    """K1: close at offsets around the notice hour, relative to the close of the bar before the notice hour."""
    offs = [-25, -7, -2, 0, 1, 3, 6, 24, 72, 168]
    rows = []
    for sym, g in ev.groupby("perp"):
        b = L.load_bars(sym, holdout)
        c = b.close
        for _, r in g.iterrows():
            h0 = r.t.floor("h")
            ref = c.get(h0 - L.H)
            if ref is None:
                continue
            row = dict(type=r.type, perp=sym, t=r.t)
            for o in offs:
                v = c.get(h0 + pd.Timedelta(hours=o))
                row[f"h{o:+d}"] = 100 * (v / ref - 1) if v is not None else np.nan
            rows.append(row)
    return pd.DataFrame(rows)


def summarize_path(p: pd.DataFrame) -> dict:
    cols = [c for c in p.columns if c.startswith("h")]
    out = {}
    for ty, g in p.groupby("type"):
        out[ty] = dict(n=int(len(g)), median={c: round(float(g[c].median()), 2) for c in cols},
                       mean={c: round(float(g[c].mean()), 2) for c in cols},
                       share_below_ref={c: round(float((g[c] < 0).mean()), 2) for c in cols})
    return out


def run(holdout: bool, versions: list[dict]):
    t0 = time.time()
    ev = load_events(holdout)
    tag = "holdout" if holdout else "design"
    print(tag, "events", len(ev), ev.type.value_counts().to_dict(), "days", ev.day.nunique())
    tr, cc = coin_pass(ev, versions, holdout)
    print("coin pass", len(tr), len(cc), f"{time.time() - t0:.0f}s")
    uni = universe(ev, versions, holdout)
    print("universe rows", len(uni), f"{time.time() - t0:.0f}s")
    nm = named()
    res, alltr = [], []
    for v in versions:
        x = select(tr, v["id"])
        x = vol_control(x, uni, nm, v["id"])
        s = stats(x, cc, v)
        s["pass"], s["fails"] = gate(s) if len(x) >= 3 else (False, ["n"])
        res.append(s)
        alltr.append(x)
    return ev, res, pd.concat(alltr), uni, cc


VID = {v["id"]: v for v in VERSIONS}


def table(res: list[dict]) -> str:
    h = "| version | rule | trades / days / coins | avg 1x | avg 2x | median | win % (BE %) | PF | day t | no best 5 days | no best 10 coins | ctrl margin (t) | trades/yr | verdict |"
    lines = [h, "|" + "---|" * 14]
    for s in res:
        if "avg" not in s:
            lines.append(f"| {s['version']} | {s['types']} {s['entry']} {s['hold_h']}h {s['stop']} | {s['trades']} | | | | | | | | | | | too few |")
            continue
        u = "R" if s["stop"] == "atr" else "%"
        lines.append(f"| {s['version']} | {s['types']} {s['entry']} {s['hold_h']}h {s['stop']} | {s['trades']} / {s['days']} / {s['coins']} | "
                     f"{s['avg']:+.2f}{u} | {s['avg2']:+.2f}{u} | {s['median']:+.2f}{u} | {s['win']:.0f} ({s['be_win']:.0f}) | {s['pf']:.2f} | "
                     f"{s['t']:.2f} | {s['no_best5_days']:+.2f} | {s['no_best10_coins']:+.2f} | {s['ctrl_margin']:+.2f} ({s['ctrl_margin_t']:.2f}) | "
                     f"{s['per_year']:.1f} | {'PASS' if s['pass'] else 'fail: ' + ','.join(s['fails'])} |")
    return "\n".join(lines)


def main():
    ev, res, tr, uni, cc = run(False, VERSIONS)
    tr.to_csv(OUT / "design_trades.csv", index=False)
    (OUT / "design_results.json").write_text(json.dumps(dict(written_utc=pd.Timestamp.now(tz="UTC").isoformat(), results=res),
                                                         indent=1, default=str))
    (OUT / "design_table.md").write_text(table(res) + "\n")
    p = path(ev)
    p.to_csv(OUT / "design_path.csv", index=False)
    (OUT / "design_path.json").write_text(json.dumps(summarize_path(p), indent=1))
    print(table(res))


if __name__ == "__main__":
    main()
