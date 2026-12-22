"""Signals and one account simulator for the 52-week lab. Decide at the close of t, trade from t+1.
Costs: 0.15% buy, 0.25% sell, one tick a side (all times k), 100-share lots; no buy on an open at the upper limit, no sale on a day locked at
the lower limit. A holding with no trade for 60 sessions is written down by half and dropped. Idle cash earns the parked asset's return, and
every rupiah that enters or leaves it pays `pcost`."""
import sys, pathlib
sys.dont_write_bytecode = True
ME = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ME.parents[1] / "round18/idx_core"))
from lib18 import *   # noqa  (rules, acct, feats, prep, pd, np, BUY_FEE, SELL_FEE)


def setup19(panel="panel.pkl"):
    m = pd.read_pickle(ME / "data" / panel); f = feats(m); P = prep(m); U = m["liq"] | m["mid"]; R = rules(m, P, U)
    C, Cf, H, L = m["C"], m["Cf"], m["H"], m["L"]; idx = P["idx"]; S = {k: R[k]["s"] for k in R}; un = U.to_numpy()
    pc = np.vstack([P["Cf"][:1], P["Cf"][:-1]]); tr = pd.DataFrame(np.fmax(P["H"] - P["L"], np.fmax(abs(P["H"] - pc), abs(P["L"] - pc))), C.index, C.columns)
    F = dict(a14=R["v10"]["a"], a22=tr.ewm(alpha=1 / 22, min_periods=22, ignore_na=True).mean().to_numpy(float), Cf=P["Cf"])
    ma = lambda n: Cf.rolling(n, min_periods=int(.9 * n)).mean().to_numpy(float)
    F |= dict(h22=Cf.rolling(22, min_periods=20).max().to_numpy(float), ma50=ma(50), ma100=ma(100), ma200=ma(200), mom=f["mom252"].to_numpy(float), hi=f["hi52"].to_numpy(float), v20=f["val20"].to_numpy(float))
    rk = lambda n: f[n].where(U).rank(axis=1, pct=True).to_numpy("float32")
    F |= dict(res=rk("resmom"), rmom=rk("mom252"), rsm=rk("smooth"), r6=rk("mom6_1"), rvol=rk("vol60"))
    F["trailres"] = f["resmom"].to_numpy(float); hh = Cf.rolling(250, min_periods=250).max().shift(1); F["newhi"] = ((C > hh) & U).to_numpy()
    F["new50"] = ((C > Cf.rolling(50).max().shift(1)) & U).to_numpy(); F["U"] = un
    X = m["X"]; F["bull"] = m["bull"].to_numpy(); F["x200"] = m["x200"].to_numpy(); F["br"] = m["br50"].to_numpy(float); F["x50"] = (X > X.rolling(50).mean()).to_numpy()
    w = pd.DataFrame(P["R"] * m["V"].to_numpy(float), idx, C.columns); F["val"] = np.nan_to_num(w.to_numpy(float)); F["cols"] = np.array(C.columns)
    P["X"] = X.to_numpy(float); return P, F, S


def park(idx, kind="none", lag=1):
    """Return of the parked asset over session t, for cash held since the close of t-1, in rupiah. Rules use data up to t-1 only.
    Gold's New York close falls after Jakarta's, so gold is taken one day late."""
    D = ME / "data"; fx = pd.read_csv(D / "ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]).pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); fx.index = pd.to_datetime(fx.index).astype("datetime64[ns]")
    usd = (fx.IDR / fx.USD).dropna(); g = pd.read_csv(D / "gold.csv", index_col=0, parse_dates=True).close; g.index = g.index.astype("datetime64[ns]")
    al = lambda s: s.reindex(s.index.union(idx)).ffill().shift(lag).reindex(idx) if lag else s.reindex(s.index.union(idx)).ffill().reindex(idx)
    U = al(usd); G = al(g) * U; y = pd.read_csv(D / "IRSTCI01IDM156N.csv", index_col=0, parse_dates=True).iloc[:, 0]; y.index = y.index.astype("datetime64[ns]") + pd.Timedelta(days=32)
    r = {"none": pd.Series(0., idx), "rp": y.reindex(y.index.union(idx)).ffill().reindex(idx).fillna(5) / 100 * .8 / 243, "gold": G.pct_change().fillna(0), "usd": U.pct_change().fillna(0) + .02 / 243 * 0}
    lvl = {"gold": G, "usd": U}
    if kind in r: return r[kind].to_numpy(float), np.zeros(len(idx), bool)
    a, n = kind.split("_"); n = int(n)                                   # e.g. gold_200: gold while above its own average, rupiah bills otherwise
    on = (lvl[a] > lvl[a].rolling(n).mean()).shift(1).fillna(False).astype(bool)
    return np.where(on, r[a], r["rp"]), (on != on.shift(1).fillna(False)).to_numpy()


def sim(P, F, s, a, b, *, key=None, N=99, wmax=.2, risk=.01, eq_w=False, st=3., tm=3., tma=None, ma="ma100", T=60, entry="stop", pyr=None, pmax=1, padd=1.,
        size=None, gate=None, gate_exit=False, pk=None, pcost=.003, psw=None, cap=1e8, k=1., seed=None, adv=.05, full=False, grow=False):
    """s: signals known at close t. tm: chandelier width in ATR22 under the 22-day closing high (None = off). T: session cap (None = off).
    pyr: add a unit each time the close is that many first-stop distances above the last buy. adv: a buy is at most this share of 20-day value.
    Lots and the volume limit are judged at a constant account of `cap`, so twenty years of compounding do not shrink today's result; grow=True
    lets the account really grow."""
    O, H, L, Cf, tk, Rr = (P[x] for x in ("O", "H", "L", "Cf", "tick", "R")); A = F["a14"]; tr = None if tm is None else F["h22"] - tm * F["a22"]; mav = F[ma] if ma else None
    rng = np.random.default_rng(seed); cash, pos, orders, sell, adds = cap, {}, [], {}, []; eq = np.empty(b - a); inv = np.empty(b - a); out = []; e0 = cap; parked = cap if pk is not None else 0.
    sf, bf = 1 - k * SELL_FEE, 1 + k * BUY_FEE; cc0 = cash
    def close(j, t, px, why):
        nonlocal cash
        p = pos.pop(j); x = px * (1 - k * tk[t, j]) * sf; cash += p["sh"] * x; out.append((p["s"], p["t"], t, j, p["paid"], p["sh"] * x, p["risk"], p["n"], why, p["e0"]))
    for t in range(a, b):
        if pk is not None: cash *= 1 + pk[t]; cash -= (abs(cash) * 2 * pcost * k if psw is not None and psw[t] else 0); cc0 = cash
        for j in list(sell):
            if np.isfinite(O[t, j]) and not P["nosell"][t, j]: close(j, t, O[t, j], sell.pop(j))
        z = 1. if grow else e0 / cap
        for j in adds:
            p = pos.get(j)
            if p is None or not np.isfinite(O[t, j]) or P["ara"][t, j]: continue
            o = O[t, j]; rp = min(p["rp0"] * padd, wmax * e0 - p["sh"] * o, cash, adv * z * F["v20"][t - 1, j]); lot = 100 * z * Rr[t, j]; rp = np.floor(rp / lot) * lot
            if rp > 0: p["sh"] += rp / (o * (1 + k * tk[t, j]) * bf); p["paid"] += rp; cash -= rp; p["n"] += 1; p["last"] = o; p["stop"] = max(p["stop"], p["raw"])
        adds = []
        if seed is not None: rng.shuffle(orders)
        keep = []
        for q in orders:
            j, lvl, at, n, sc, sg = q
            if j in pos: continue
            if not np.isfinite(O[t, j]):
                if n > 1: keep.append((j, lvl, at, n - 1, sc, sg))
                continue
            if (entry == "open" or H[t, j] >= lvl) and not P["ara"][t, j] and len(pos) < N:
                raw = O[t, j] if entry == "open" else max(O[t, j], lvl); px = raw * (1 + k * tk[t, j]) * bf
                rp = min(e0 * (min(wmax, 1 / N) if eq_w else min(wmax, risk * sc * raw / (st * at))), cash, adv * z * F["v20"][t - 1, j]); lot = 100 * z * Rr[t, j]; rp = np.floor(rp / lot) * lot
                if rp > .002 * e0: pos[j] = dict(sh=rp / px, raw=raw, s=sg, t=t, stop=raw - st * at, at=at, paid=rp, rp0=rp, risk=rp * st * at / raw, e0=e0, n=1, last=raw, seen=t); cash -= rp
            elif n > 1: keep.append((j, lvl, at, n - 1, sc, sg))
        orders = keep
        mv = 0.
        for j in list(pos):
            p = pos[j]
            if np.isfinite(L[t, j]):
                p["seen"] = t
                if L[t, j] <= p["stop"] and not P["nosell"][t, j] and j not in sell: close(j, t, min(p["stop"], O[t, j]) if t > p["t"] else p["stop"], "stop"); continue
            elif t - p["seen"] >= 60: cash += .5 * p["sh"] * Cf[t, j]; out.append((p["s"], p["t"], t, j, p["paid"], .5 * p["sh"] * Cf[t, j], p["risk"], p["n"], "dead", p["e0"])); pos.pop(j); sell.pop(j, None); continue
            mv += p["sh"] * Cf[t, j]
        if pk is not None: cash -= k * pcost * abs(cash - cc0)
        e0 = cash + mv; eq[t - a] = e0; inv[t - a] = mv / e0
        shut = gate is not None and not gate[t]
        for j, p in pos.items():
            if j in sell: continue
            c = Cf[t, j]
            if (tr is not None and c < (F["h22"][t, j] - tma * F["a22"][t, j] if tma and p["n"] > 1 else tr[t, j])) or (mav is not None and c < mav[t, j]) or (T and t - p["t"] >= T - 1): sell[j] = "exit"
            elif shut and gate_exit: sell[j] = "gate"
            elif pyr and p["n"] <= pmax and c >= p["last"] + pyr * st * p["at"]: adds.append(j)
        if shut: orders = [] if gate_exit else orders; continue
        room = N - len(pos) + len(sell)
        if room <= 0: continue
        js = np.where(s[t])[0]
        if len(js):
            have = {x[0] for x in orders}; js = [j for j in js if j not in pos and j not in have and np.isfinite(A[t, j])]
            if key is not None: js.sort(key=lambda j: -(key[t, j] if np.isfinite(key[t, j]) else -9)); js = js[:room if N < 99 else None]
            orders += [(j, H[t, j] * (1 + tk[t, j]), A[t, j], 2 if entry == "stop" else 1, 1. if size is None else size[t, j], t) for j in js]
    for j in list(pos): close(j, b - 1, Cf[b - 1, j], "open")
    e = pd.Series(eq, P["idx"][a:b]); e.attrs["expo"] = float(inv.mean()); T = pd.DataFrame(out, columns="s in out j paid got risk n why e0".split()); T["r"] = (T.got - T.paid) / T.risk; T["pnl"] = (T.got - T.paid) / T.e0
    return (e, T, inv) if full else (e, T)


def met(r):
    """CAGR %, Sharpe, max drawdown % of daily returns."""
    r = r.fillna(0); q = (1 + r).cumprod(); return 100 * (q.iloc[-1] ** (243 / len(r)) - 1), r.mean() / r.std() * 243 ** .5 if r.std() > 0 else 0, 100 * (q / q.cummax() - 1).min()


def years(r): return (100 * ((1 + r.fillna(0)).groupby(r.index.year).prod() - 1)).round(0).astype(int).to_dict()
