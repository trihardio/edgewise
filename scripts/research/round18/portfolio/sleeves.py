"""Daily returns and exposures of each sleeve, marked to market. Usage: sleeves.py crypto | idx   -> cache/<sleeve>.parquet
Columns: ret, ret2 (2x costs), gross (notional / sleeve equity), long (long notional), risk (open risk at the stops, share of equity).
Calendar: UTC days. An IDX session closes at 09:00 UTC, so its return is booked on the same UTC day, 15 h before the crypto mark."""
import os, sys
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent; R17 = HERE.parents[1] / "round17"; CACHE = HERE / "cache"


def save(nm, **c):
    d = pd.DataFrame(c); d.index = pd.DatetimeIndex(d.index).as_unit("ns"); d.to_parquet(CACHE / f"{nm}.parquet")
    r = d.ret; print(f"{nm:7} {d.index[0].date()} {d.index[-1].date()} sum {r.sum()*100:.1f}% 2x {d.ret2.sum()*100:.1f}% gross {d.gross.mean():.2f} max {d.gross.max():.2f} risk {d.risk.mean()*100:.2f}%", flush=True)


def flow():
    sys.path.insert(0, str(R17)); import book as K, audit_book as A
    B = K.Book(seal=None); W = A.ens(B); x = B.pnl(W); s = slice("2020-09-01", "2026-11-30")
    print("flow 2024-26:", {k: round(float(v), 2) for k, v in K.stat(x["2024-01-01":"2026-11-30"]).items()}, "design", {k: round(float(v), 2) for k, v in K.stat(x["2020-09":"2023-12"]).items()})
    maj = [c for c in W.columns if c.split(":")[1] in K.MAJ]
    save("flow", ret=x[s], ret2=B.pnl(W, 2)[s], gross=W.abs().sum(axis=1)[s], long=W.clip(lower=0).sum(axis=1)[s], risk=0 * x[s], maj=W[maj].abs().sum(axis=1)[s])


def gap():
    out = []
    for m in ("design", "sealed"):
        h = pd.read_parquet(R17 / f"gap/cache/inventory_{m}_h.parquet"); t = pd.read_csv(R17 / f"gap/inventory_{m}_trades.csv", parse_dates=["t", "out"])
        d = pd.DataFrame({"ret": (1 + h.ret).groupby(h.index.floor("D")).prod() - 1, "n": h.n.groupby(h.index.floor("D")).mean()})
        maj = t.sym.isin(["BTCUSDT", "ETHUSDT"]).to_numpy(); side = np.where(maj, .0019, .0035) * .75 / 30     # both legs, 0.75/30 of the account a pair
        x = sum(pd.Series(side, t[c].dt.floor("D")).groupby(level=0).sum().reindex(d.index).fillna(0) for c in ("t", "out"))
        d["ret2"] = d.ret - x; out.append(d)
        r = d.ret2; print("gap", m, f"{((1+d.ret).prod()**(365.25/len(d))-1)*100:.1f}%/yr, 2x (rebuilt from trades) {((1+r).prod()**(365.25/len(d))-1)*100:.1f}%/yr")
    d = pd.concat(out); save("gapA", ret=d.ret, ret2=d.ret2, gross=d.n * .75 / 30 * 2, long=d.n * .75 / 30, risk=0 * d.ret)


def listing(risk=.0025):
    sys.path.insert(0, str(R17 / "listing")); import lib, x2
    t = pd.concat([pd.read_parquet(R17 / f"listing/out/{f}_v0.parquet") for f in ("design", "final")]); t = t[t.time >= "2020-06-01"]
    days = pd.date_range("2020-06-01", "2026-11-30", tz="UTC"); z = {k: pd.Series(0.0, days) for k in ("ret", "ret2", "gross", "risk")}; gapR = []
    U = lib.universe()
    for r in t.itertuples():
        u = U[(U.symbol == r.sym) & (U.exchange == r.exchange)].iloc[0]
        b = x2.daily(lib.bars(u["exchange"], r.sym, "1h", u.get("last_traded_bar"), u.get("first_traded_bar"))); b = b[(b.index >= r.time) & (b.index <= r.exit_time)]
        c = b["close"].reindex(pd.date_range(r.time, r.exit_time)).ffill(); c = c.where(c.notna(), r.entry)
        f = lib.funding(u["exchange"], r.sym); fd = (f[(f.index > r.time) & (f.index <= r.exit_time)] if f is not None else pd.Series(dtype=float, index=pd.DatetimeIndex([], tz="UTC")))
        fd = fd.groupby((fd.index - pd.Timedelta(minutes=1)).floor("D")).sum().reindex(c.index).fillna(0)
        half = c.index >= r.part_t.floor("D") if pd.notna(r.part_t) else np.zeros(len(c), bool); q = np.where(half, .5, 1.0)
        cum = q * (r.entry - c) + (1 - q) * r.dist + (fd * q * c).cumsum() - 5e-4 * r.entry
        cum = (cum / r.dist).to_numpy(copy=True); gapR.append(r.R - cum[-1] if len(cum) else 0)
        cum[-1] = r.R; d = np.diff(cum, prepend=0.0)                         # last day: the study's own R, so trade sums are exact
        # an exit stamped 00:00 happens at that day's open: the last mark belongs to the day itself (one day late at most)
        z["ret"].loc[c.index] += risk * d; x = risk * 2 * (5e-4 + lib.slip_of(r.sym)) / r.S
        z["ret2"].loc[c.index[-1]] -= x; live = c.index[:-1]
        z["gross"].loc[live] += risk / r.S * q[:-1]; z["risk"].loc[live] += risk * np.where(half[:-1], 0, 1)
    z["ret2"] += z["ret"]; e = np.array(gapR); print("listing: trades", len(t), "residual R booked on the last day: mean %.3f, median abs %.3f" % (e.mean(), np.median(abs(e))))
    v = t[t.time >= "2024-07-01"]; print("mean R", round(v.R.mean(), 3), "2x approx", round((v.R - 2 * (5e-4 + v.sym.map(lib.slip_of)) / v.S).mean(), 3))
    save("listing", ret=z["ret"], ret2=z["ret2"], gross=z["gross"], long=0 * z["ret"], risk=z["risk"])


def unpassed():
    v = pd.read_csv(HERE.parents[1] / "round14/w3_options/out/fin_trades_V36.csv", parse_dates=["entry", "exit"]); q = pd.read_parquet(HERE.parents[3] / "data/results/research/lit_amd/r3/nq/stack.parquet"); q = q[q.filled]
    for nm, t, x, r in (("v36", v.exit, None, v.R), ("litnq", q.exit_t, None, q.r)):
        d = pd.Series(.0025 * r.to_numpy(float), pd.DatetimeIndex(t).floor("D")).groupby(level=0).sum().reindex(pd.date_range(t.min().floor("D"), t.max().floor("D"))).fillna(0)
        save(nm, ret=d, ret2=d, gross=0 * d, long=0 * d, risk=0 * d)


def idx():
    sys.path[:0] = [str(R17 / "idx_hit"), str(R17 / "idx")]
    import sealed as Z                                    # idx_hit's module; its __main__ block does not run on import
    from book import groups, stats
    from v10 import v10_signals, run_v10
    m = Z.load(sealed=True); f = Z.feats(m); P = Z.prep_done(m); account = Z.account; S = Z.signals(m, f, P); G = groups(m); pr = f["smooth"].to_numpy(float); U = m["liq"] | m["mid"]
    Cf = m["Cf"]; ix = P["idx"]; end = "2026-12-12"
    s, a14, tr3, m100 = v10_signals(m, P, U, m["bull"])
    # Alt v4: v10 without the 12-month return test, ATR at most 6%, the three breakout checks, a 4 ATR trail
    hh = Cf.rolling(250, min_periods=250).max(); ma = lambda n: Cf.rolling(n, min_periods=int(.9 * n)).mean()
    ap = pd.DataFrame(a14, ix, Cf.columns) / Cf * 100; prk = ap.rolling(250, min_periods=200).rank(pct=True) * 100
    H, L = m["H"], m["L"]; vol = m["V"] / m["V"].rolling(20, min_periods=15).mean()
    alt = (m["C"] > hh.shift(1)) & (hh.shift(1) <= hh.shift(21)) & (ma(50) > ma(200)) & (prk < 67) & (ap <= 6) & (vol > 1.2) & (m["C"] >= L + .5 * (H - L)) & (ma(50) > ma(50).shift(20)) & U
    alt = alt.to_numpy() & m["bull"].to_numpy()[:, None]
    pc = np.vstack([P["Cf"][:1], P["Cf"][:-1]]); a22 = pd.DataFrame(np.fmax(P["H"] - P["L"], np.fmax(abs(P["H"] - pc), abs(P["L"] - pc))), ix, Cf.columns).ewm(alpha=1 / 22, min_periods=22, ignore_na=True).mean()
    hi22 = Cf.rolling(22, min_periods=20).max(); sg = {"v10": (s, a14, tr3, m100), "altv4": (alt, a14, (hi22 - 4 * a22).to_numpy(float), m100)}
    assert np.allclose((hi22 - 3 * a22).to_numpy(float), tr3, equal_nan=True)
    c = Cf.to_numpy(float)

    def expo(e, T, rk, part=False):      # part: a third is sold at entry + 2.5 ATR, then the stop is at cost (no open risk)
        g, k = np.zeros(len(e)), np.zeros(len(e)); i0 = ix.get_loc(e.index[0]); v = e.to_numpy()
        for r in T.itertuples():
            a, b = e.index.get_loc(getattr(r, "_1")), e.index.get_loc(r.out); px = c[i0 + a:i0 + b, r.j]
            if b <= a: continue
            left = np.ones(b - a)
            if part:
                raw = P["O"][i0 + a, r.j]; hit = np.where(P["H"][i0 + a + 1:i0 + b, r.j] >= raw * (1 + 2.5 * r.r / r.w / 6) * (1 + P["tick"][i0 + a + 1:i0 + b, r.j]))[0]
                if len(hit): left[hit[0] + 1:] = 0
            g[a:b] += r.w * v[max(a - 1, 0)] * px / px[0] * (2 + left) / 3; k[a:b] += rk(r) * v[max(a - 1, 0)] * left
        return g / v, k / v
    for n, q in sg.items():
        z = [run_v10(P, q, "2020-01-01", end, seed=i) for i in range(15)]; cg = [stats(e)["cagr"] for e, _ in z]; j = int(np.argsort(cg)[7])
        print(n, "2020-26, median of 15 seeds: cagr %.1f sharpe %.2f dd %.1f, trades/yr %.0f; seed range %.1f..%.1f" % (cg[j], stats(z[j][0])["sh"], stats(z[j][0])["dd"], len(z[j][1]) / 7, min(cg), max(cg)))
        e, T = run_v10(P, q, "2008-01-01", end, seed=j); e2, _ = run_v10(P, q, "2008-01-01", end, seed=j, k=2.0); g, k = expo(e, T, lambda r: r.w * 3 * r.atr)
        save(n, ret=e.pct_change().fillna(0), ret2=e2.pct_change().fillna(0), gross=g, long=g, risk=k)
    for n in "AB":
        e, T = account(P, S[n], "2020-01-01", end, pr, group=G); print("hit", n, "2020-26:", {k: round(float(v), 2) for k, v in Z.astats(e, T).items()})
        e, T = account(P, S[n], "2008-01-01", end, pr, group=G); e2, _ = account(P, S[n], "2008-01-01", end, pr, group=G, k=2.0); g, k = expo(e, T, lambda r: r.r, True)
        save("hit" + n, ret=e.pct_change().fillna(0), ret2=e2.pct_change().fillna(0), gross=g, long=g, risk=k)
    save("ihsg", ret=m["X"].pct_change().fillna(0)["2008":], ret2=m["X"].pct_change().fillna(0)["2008":], gross=1.0, long=1.0, risk=0.0)


if __name__ == "__main__":
    [f() for f in ({"crypto": (flow, gap, listing, unpassed), "idx": (idx,)} | {g.__name__: (g,) for g in (flow, gap, listing, unpassed)})[sys.argv[1]]]
