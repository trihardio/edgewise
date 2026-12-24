"""Shared pieces of lab rule_files: the IDX daily panel, the app's own signals on it, a trade walker that must equal the app's engine
(parity.py checks it), and one account.

Signals come from `lemma.strategies.spec.build_signals` on the unchanged YAML. Market breadth and the IHSG regime are recomputed from the
panel, so they count the companies listed on that day, dead ones included. Decide at the close of session t, fill at the open of t+1 (or a
buy stop during it). Costs: 0.15% buy, 0.25% sell, one tick a side on the real price, 100-share lots, no buy on a limit-up lock, no sale on
a limit-down lock. A company that stops trading while held is written down by half 60 sessions later."""
import copy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RES = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lemma.backtest.engine import Costs, _locks  # noqa: E402
from lemma.data import breadth, regime  # noqa: E402
from lemma.strategies import spec as spec_mod  # noqa: E402
from lemma.strategies.spec import build_signals, load_spec  # noqa: E402

DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
FROM = pd.Timestamp("2008-01-01")   # warm-up; accounts start in 2010
FLOOR = 1e9                         # Rp a day, median of 20 sessions: the live scan's own floor (scan.IDX_MIN_VALUE)
BUY, SELL = 0.0015, 0.0025
DAILY = ["idx-52w-high-hold-alt-v3", "idx-52w-high-hold-alt-v4", "idx-52w-high-hold-v10", "idx-52w-high-hold-v8", "idx-52w-high-hold-v9",
         "idx-calm-uptrend-v3", "idx-calm-uptrend-v4", "idx-calm-uptrend-v5", "idx-daily-gap-down-reversal", "idx-daily-prior-day-high-break",
         "idx-elliott-wave3-swing-v10", "idx-elliott-wave3-swing-v11", "idx-foreign-accumulation", "idx-harmonic-prz-swing-v2",
         "idx-near-high-squeeze-release-momentum", "idx-recovery-leaders", "idx-turtle-breakout-sweep-v2", "idx-turtle-breakout-sweep"]


def tick(p):
    p = np.asarray(p, float)
    return np.select([p < 200, p < 500, p < 2000, p < 5000], [1., 2., 5., 10.], 25.)


def spec_of(stem, folder="strategies"):
    return load_spec(ROOT / folder / f"{stem}.yaml")


def panel(which="new"):
    f = RES / ("round22/idx_dead/data/panel_repaired.pkl" if which == "new" else "round19/idx52w/data/panel.pkl")
    m = pd.read_pickle(f)
    m = {k: v[v.index >= FROM] for k, v in m.items()}
    m = {k: (v.where(m["C"].notna()) if k in "OHLRV" else v) for k, v in m.items()}
    for k in "OHL":                                              # a traded day without an open, high or low: use the close
        m[k] = m[k].fillna(m["C"])
    m["H"] = np.maximum(m["H"], np.maximum(m["O"], m["C"]))
    m["L"] = np.minimum(m["L"], np.minimum(m["O"], m["C"]))
    val = (m["R"] * m["V"]).fillna(0.)
    m["val20"] = val.rolling(20, min_periods=20).median()
    m["liq"] = (m["val20"] >= FLOOR) & m["C"].notna()
    m["X"] = m["X"].astype(float)
    alive = m["C"].notna()
    life = alive.cummax() & alive[::-1].cummax()[::-1]           # first to last traded day
    cf = m["C"].ffill().where(life)
    br = pd.DataFrame({"n": cf.notna().sum(axis=1)})
    for w in (20, 50, 200):
        ma = cf.rolling(w, min_periods=w).mean()
        have = ma.notna() & cf.notna()
        br[f"above{w}"] = ((cf > ma) & have).sum(axis=1) / have.sum(axis=1).where(have.sum(axis=1) >= 20)
    m["br"] = br
    m["reg"] = regime.label(m["X"])
    return m


def patch(m):
    """The DSL's breadth() and regime('idx') read the panel instead of today's local tables."""
    breadth.table = lambda market="idx": m["br"]
    old = regime.table
    regime.table = lambda market: m["reg"] if market == "idx" else old(market)


def bars(m, j):
    """One stock's own traded days as an app-style frame, and their row numbers in the panel."""
    c = m["C"].iloc[:, j].to_numpy(float)
    k = np.flatnonzero(np.isfinite(c))
    df = pd.DataFrame({n: m[q].iloc[k, j].to_numpy(float) for n, q in zip(("open", "high", "low", "close", "volume"), "OHLCV")},
                      index=m["C"].index[k].tz_localize("UTC"))
    df["volume"] = df["volume"].fillna(0.)
    df.attrs["symbol"] = m["C"].columns[j]
    return df, k


def manage_of(spec):
    e, man = spec.exit, spec.exit.get("manage") or {}
    tr = man.get("trail") or {}
    return dict(tstop=e.get("time_stop_bars"), soft=e.get("soft_time_stop_bars"), be=man.get("breakeven_at_r"),
                parts=sorted((float(x["at_r"]), float(x["pct"]) / 100) for x in man.get("partials") or []),
                locks=[(float(x["at_r"]), float(x["to_r"])) for x in man.get("lock") or []],
                trail=(int(tr.get("length", 14)), float(tr["mult"]), float(tr.get("after_r", 0) or 0)) if tr.get("mult") else None,
                stp=((spec.raw.get("entry") or {}).get("stop") or {}).get("within_bars"))


def walk(o, h, l, c, ent, sd, xl, lu, ld, slip, tk, man, tr_atr=None, buy=BUY, sell=SELL, td=None, every=False):
    """Long trades of one stock, one at a time, bar for bar as engine.run does it. Lists in, tuples out:
    (signal bar, entry bar, entry price, exit bar, exit price, net return on the entry value, stop distance / entry, reason)."""
    out, n, i0 = [], len(c), 0                                   # every: each signal as its own trade, for account(), which knows what it holds
    tstop, soft, be_r, parts, locks, stp = man["tstop"], man["soft"], man["be"], man["parts"], man["locks"], man["stp"]
    tmult, tafter = (man["trail"][1], man["trail"][2]) if man["trail"] else (0., 0.)
    for s in ent:                                                # signal bars, ascending
        if s < i0 or s + 1 >= n or not sd[s] > 0:
            continue
        dist, i, e, fb = sd[s], s + 1, None, False
        if stp:
            sp = h[s] + tk[s]
            for i in range(s + 1, min(s + 1 + max(int(stp), 1), n)):
                if h[i] >= sp and not lu[i]:
                    e, fb = max(o[i], sp), True
                    break
            if e is None:                                        # expired: a new signal counts from the bar the order died on
                i0 = 0 if every else min(s + int(stp), n)
                continue
        elif lu[i]:
            i0 = 0 if every else i
            continue
        else:
            e = o[i]
        e *= 1 + slip[i]
        stop, qty, got, best, np_, stuck, ein, reason = e - dist, 1., 0., e, 0, None, i, None
        tgt = e + td[s] if td is not None and td[s] == td[s] else float("inf")
        while True:
            px = None
            if i > ein:
                held = i - ein
                if stuck:
                    px, reason = o[i], stuck
                elif xl[i - 1]:
                    px, reason = o[i], "exit_rule"
                elif tstop and held >= tstop:
                    px, reason = o[i], "time_stop"
                elif soft is not None and soft and held >= soft and c[i - 1] > e:
                    px, reason = o[i], "soft_time_stop"
                if px is not None and ld[i]:
                    stuck, px = reason, None
                if px is None:
                    r = (best - e) / dist
                    if be_r is not None and r >= be_r:
                        stop = max(stop, e * (1 + buy + sell + 2 * slip[ein]))
                    for at, to in locks:
                        if r >= at:
                            stop = max(stop, e + to * dist)
                    if tr_atr is not None and r >= tafter and tr_atr[i - 1] == tr_atr[i - 1]:
                        stop = max(stop, best - tmult * tr_atr[i - 1])
            if px is None:
                oi = sp if fb and i == ein and o[i] < sp else o[i]
                if not (oi <= stop or l[i] <= stop):
                    while np_ < len(parts):
                        lvl = e + parts[np_][0] * dist
                        if h[i] < lvl:
                            break
                        q = min(parts[np_][1], qty)
                        np_ += 1
                        if 0 < q < qty:
                            p = max(lvl, oi)
                            got += q * p * (1 - slip[i]) * (1 - sell)
                            qty -= q
                    if h[i] >= tgt:
                        px, reason = max(tgt, oi), "target"
                elif ld[i]:
                    stuck = stuck or ("stop_gap" if oi <= stop else "stop")
                elif oi <= stop:
                    px, reason = oi, "stop_gap"
                else:
                    px, reason = stop, "stop"
            if px is None and i == n - 1:
                px, reason = c[i], "end_of_data"
            if px is not None:
                got += qty * px * (1 - slip[i]) * (1 - sell)
                out.append((s, ein, e, i, px, got / (e * (1 + buy)) - 1, dist / e, reason))
                i0 = 0 if every else i                           # the engine may enter again on the bar it left
                break
            best = max(best, h[i])
            i += 1
    return out


REASONS = ["exit_rule", "time_stop", "soft_time_stop", "stop", "stop_gap", "end_of_data", "target"]
AT_OPEN = {0, 1, 2, 4}


class Table:
    """Panel arrays in the shape the walker wants, once. kind: idx | coin | us; `slip` = a fraction a side per column (coins, US stocks)."""

    def __init__(self, m, kind="idx", slip=None):
        self.m, self.days, self.cols, self.kind = m, m["C"].index, list(m["C"].columns), kind
        self.buy, self.sell = {"idx": (BUY, SELL), "coin": (.001, .001), "us": (.0005, .0005)}[kind]
        self.ppy = {"idx": 242, "coin": 365, "us": 252}[kind]
        self.k, self.b = {}, {}
        for j in np.flatnonzero(m["liq"].any().to_numpy()):
            df, k = bars(m, j)
            if len(k) < 60:
                continue
            o, h, l, c = (df[x].to_numpy(float) for x in ("open", "high", "low", "close"))
            if kind != "idx":
                no = np.zeros(len(k), bool)
                self.k[j] = k
                self.b[j] = dict(o=o, h=h, l=l, c=c, lu=no, ld=no, slip=np.full(len(k), float(slip[j])), tk=np.zeros(len(k)))
                continue
            lu, ld = _locks(self.cols[j], o, h, l, c)
            real = m["R"].iloc[k, j].ffill().bfill().to_numpy(float)
            real = np.where(np.isfinite(real) & (real > 0), real, c)
            s = tick(real) / real
            hi_real = h * real / c
            self.k[j] = k
            self.b[j] = dict(o=o, h=h, l=l, c=c, lu=lu, ld=ld, slip=s,
                             tk=tick(hi_real) * c / real)
        self.cf = m["C"].ffill().to_numpy(float)
        self.val = m["val20"].to_numpy(float)
        self.real = m["R"].ffill().to_numpy(float)
        self.last = np.array([k[-1] if (k := np.flatnonzero(np.isfinite(m["C"].iloc[:, j].to_numpy()))).size else -1 for j in range(len(self.cols))])


def trades(T, sig, man, gate=None, xl=None, sd=None, tr_atr=None, cost=1.0, td=None, every=False):
    """All trades of one rule. `sig`: dict of T x N arrays ent, sd, xl. `gate`: extra T x N or T bool on the signal day."""
    ent = sig["ent"] & T.m["liq"].to_numpy()
    if gate is not None:
        ent = ent & (gate if gate.ndim == 2 else gate[:, None])
    xl = sig["xl"] if xl is None else xl
    sd = sig["sd"] if sd is None else sd
    rows = []
    for j, k in T.k.items():
        e = np.flatnonzero(ent[k, j])
        if not len(e):
            continue
        b = T.b[j]
        sl = b["slip"] * cost
        w = walk(b["o"], b["h"], b["l"], b["c"], e.tolist(), sd[k, j].astype(float), xl[k, j], b["lu"], b["ld"], sl, b["tk"], man,
                 None if tr_atr is None else tr_atr[k, j].astype(float), T.buy * cost, T.sell * cost, None if td is None else td[k, j].astype(float), every)
        rows += [(j, k[a], k[i], p, k[x], q, r, d, REASONS.index(z)) for a, i, p, x, q, r, d, z in w]
    t = pd.DataFrame(rows, columns=["j", "sig", "tin", "pin", "tout", "pout", "ret", "dist", "why"])
    n = len(T.days)
    dead = (t.why == 5) & (T.last[t.j.to_numpy()] < n - 60) if len(t) else pd.Series(dtype=bool)
    if T.kind == "idx" and len(t) and dead.any():                             # stopped trading while held: half is lost, 60 sessions later
        t.loc[dead, "ret"] = (1 + t.loc[dead, "ret"]) * .5 - 1
        t.loc[dead, "tout"] = np.minimum(t.loc[dead, "tout"] + 60, n - 1)
    t["R"] = t.ret / t.dist
    return t.sort_values(["tin", "j"], ignore_index=True)


def account(T, t, start="2010-01-01", seed=0, risk=.01, wmax=.2, slots=99, eq0=1e8, order=None, cost=1.0, detail=False):
    """One Rp 100 million account taking the trades in time order. Same-day ties at random (seed) or by `order` (T x N, high first).
    Equity is marked at every close. Returns the daily returns, or (returns, taken trades)."""
    n, i0 = len(T.days), T.days.searchsorted(pd.Timestamp(start))
    rng = np.random.default_rng(seed)
    key = rng.random(len(t)) if order is None else -np.nan_to_num(order[t.sig.to_numpy(), t.j.to_numpy()], nan=-1e9)
    q = t.assign(key=key).sort_values(["tin", "key"], kind="stable")
    A = q[["j", "tin", "pin", "tout", "ret", "dist", "why"]].to_numpy(float)
    pos_of = {}
    for r, d in enumerate(A[:, 1].astype(int)):
        pos_of.setdefault(d, []).append(r)
    cash, held, eq, out, taken = eq0, [], eq0, np.zeros(n), []
    cf = T.cf
    for d in range(i0, n):
        keep, gone = [], set()
        for p in held:                                           # exits at the open first: their money buys today
            if p[2] == d and p[4]:
                cash += p[1] * (1 + p[3])
                gone.add(p[0])
            else:
                keep.append(p)
        held = keep
        have, z = {p[0] for p in held} | gone, eq / eq0           # lots and the volume limit at a constant account of eq0
        for r in pos_of.get(d, ()):
            if len(held) >= slots:
                break
            j, _, pin, tout, ret, dist, why = A[r]
            j, tout = int(j), int(tout)
            if j in have:
                continue
            v = min(risk * eq / dist, wmax * eq, cash, .05 * z * T.val[d - 1, j] if T.val[d - 1, j] > 0 else 0)
            if T.kind == "idx":
                lot = 100 * z * T.real[d, j]
                v = np.floor(v / lot) * lot if lot > 0 else 0
            if v <= 0:
                continue
            cash -= v
            have.add(j)
            held.append((j, v, tout, ret, int(why) in AT_OPEN and tout > d, pin))
            taken.append((r, d, v / eq))
        keep, mv = [], 0.
        for p in held:
            if p[2] == d and not p[4]:
                cash += p[1] * (1 + p[3])
                gone.add(p[0])
            else:
                keep.append(p)
                mv += p[1] * cf[d, p[0]] / p[5]
        held = keep
        new = cash + mv
        out[d] = new / eq - 1
        eq = new
    s = pd.Series(out[i0:], T.days[i0:], name="ret")
    if not detail:
        return s
    k = q.iloc[[x[0] for x in taken]].reset_index(drop=True)
    k["w"] = [x[2] for x in taken]
    return s, k


def stats(s, ppy=242):
    e = (1 + s).cumprod()
    y = len(s) / ppy
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1) if e.iloc[-1] > 0 else -100., sh=round(float(s.mean() / s.std() * ppy ** .5), 2) if s.std() else 0.,
                dd=round(100 * float((1 - e / np.maximum(e.cummax(), 1)).max()), 1))


def years(s):
    return {int(y): round(100 * float((1 + g).prod() - 1), 1) for y, g in s.groupby(s.index.year)}


def med(T, t, seeds=5, **kw):
    """Median account over `seeds` random orders of same-day signals: (stats, series of the median run)."""
    if not len(t):
        s = pd.Series(0., T.days[T.days >= kw.get("start", "2010-01-01")])
        return stats(s), s
    runs = [account(T, t, seed=i, **kw) for i in range(seeds)]
    c = [stats(r)["cagr"] for r in runs]
    s = runs[int(np.argsort(c)[len(c) // 2])]
    return stats(s), s


def row(T, t, **kw):
    """One line of a grid: daily returns, then number, win share, mean R and mean return of the trades the account really took."""
    if not len(t):
        return np.zeros(int((T.days >= kw.get("start", "2010-01-01")).sum()), "float32"), 0, 0., 0., 0.
    s, k = account(T, t, detail=True, **kw)
    return s.to_numpy("float32"), len(k), float((k.ret > 0).mean()), float(k.R.mean()), float(k.ret.mean())


def exit_lines(m):
    """Trailing and average lines on each stock's own traded days, as T x N float32 arrays."""
    C, n = m["C"], m["C"].shape
    z = {k: np.full(n, np.nan, "float32") for k in ("a14", "a22", "h22", "ma20", "ma50", "ma100", "ma200", "mom", "vol")}
    from lemma.ta.indicators import atr
    for j in np.flatnonzero(m["liq"].any().to_numpy()):
        df, k = bars(m, j)
        if len(k) < 30:
            continue
        c = df["close"]
        z["a14"][k, j], z["a22"][k, j] = atr(df, 14), atr(df, 22)
        z["h22"][k, j] = c.rolling(22, min_periods=22).max()
        for w in (20, 50, 100, 200):
            z[f"ma{w}"][k, j] = c.rolling(w).mean()
        z["mom"][k, j] = c / c.shift(252) - 1
        z["vol"][k, j] = c.pct_change().rolling(250, min_periods=200).std()
    return z


def variant(spec, **exit_or_entry):
    """A copy of the spec's raw dict with changed parts, for parity checks and new files."""
    raw = copy.deepcopy(spec.raw)
    raw.update(exit_or_entry)
    return raw


__all__ = [n for n in dir() if not n.startswith("__")]
_ = (Costs, build_signals, spec_mod)
