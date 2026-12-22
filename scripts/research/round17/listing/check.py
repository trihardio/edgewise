"""Design only: truncation causality test (20 random signals), deflated Sharpe, exploratory BTC hedge."""
import json, os, random
if __name__ == "__main__": os.environ["SEAL"] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import numpy as np, pandas as pd
from statistics import NormalDist
import core, lib, x2

H = lib.HERE
U = core.coins().set_index("symbol")
T = {v: pd.read_parquet(H / f"out/design_{v}.parquet") for v in ("v0", "v5")}

def day_bars(sym):
    r = U.loc[sym]
    h1 = lib.bars(r["exchange"], sym, "1h", r.get("last_traded_bar"), r.get("first_traded_bar"))
    return x2.daily(h1[h1.index < lib.X2_CUT + pd.Timedelta(days=90)])

def causality(t, p, n=20):
    bad = 0
    for r in t.sample(n, random_state=17).itertuples():
        row = dict(U.loc[r.sym]); row["symbol"] = r.sym
        lst, _ = core.listing_day(row)
        d = day_bars(r.sym); i = d.index.get_loc(r.sig_day)
        full, cut = x2.signals(d, lst, p), x2.signals(d.iloc[:i + 1], lst, p)
        bad += not (full[0][i] and cut[0][i] and np.isclose(full[1][i], cut[1][i]) and np.isclose(r.dist, cut[1][i]))
    return bad

def hedge(t, k=1.0):
    """R with an equal-dollar BTC long: in at the signal-day close, out at each leg's exit-day close (previous close
    for an exit at the open); taker 0.05% + 2 bps a side, real BTC funding. Also the daily mark-to-market series."""
    b = lib.bars("binance", "BTCUSDT", "1h"); b = x2.daily(b[b.index < lib.X2_CUT + pd.Timedelta(days=90)])["close"]
    f = lib.funding("binance", "BTCUSDT")
    cost = 2 * k * (lib.FEE["binance"] + lib.SLIP["major"])
    D = pd.Timedelta(days=1)
    out, mtm_u, mtm_h = [], {}, {}
    for sym, g in t.groupby("sym"):
        c = day_bars(sym)["close"]
        for r in g.itertuples():
            ent = r.time
            last = r.exit_time.floor("D") - (D if r.exit_time == r.exit_time.floor("D") else 0 * D)
            last = max(last, ent - D)
            part = r.part_t if pd.notna(r.part_t) else None
            legs = [(last, 0.5), (min(part, last), 0.5)] if part is not None else [(last, 1.0)]
            b0 = b.asof(ent - D)
            hp = 0.0
            for when, frac in legs:
                fund = f[(f.index > ent) & (f.index <= max(when + D, ent))].sum()
                hp += frac * (b.asof(when) / b0 - 1 - fund - cost)
            out.append((r.Index, hp / r.S))
            w = getattr(r, "w", 1.0)
            prev_c, prev_b, su, sh = r.entry, b0, 0.0, 0.0
            for day in pd.date_range(ent, max(last, ent)):
                q = 0.5 if part is not None and day > part else 1.0
                cl, bt = c.asof(day), b.asof(day)
                du = q * (prev_c - cl) / r.dist
                dh = du + q * (bt - prev_b) / b0 / r.S
                mtm_u[day] = mtm_u.get(day, 0) + w * du; mtm_h[day] = mtm_h.get(day, 0) + w * dh
                su += du; sh += dh; prev_c, prev_b = cl, bt
            end = max(last, ent)            # costs, funding, intraday exit prices: booked on the last day
            mtm_u[end] += w * (r.R - su); mtm_h[end] += w * (r.R + hp / r.S - sh)
    h = pd.Series(dict(out))
    return t["R"] + h.reindex(t.index), pd.Series(mtm_u).sort_index(), pd.Series(mtm_h).sort_index()

def mdd(s):
    c = s.cumsum(); return float((c.cummax().clip(lower=0) - c).max())

if __name__ == "__main__":
    for v, p in (("v0", x2.P()), ("v5", x2.P(be_r=1.5, part_r=1.25))):
        print("causality", v, "mismatches of 20:", causality(T[v], p))
    # deflated Sharpe of v5, choose slice, per-trade, N = versions tried
    srs = [(lambda R: R.mean() / R.std())(pd.read_parquet(q)["R"]) for q in (H.parents[1] / "round16/p2_crypto/out/passes").glob("X2-*_choose.parquet")]
    R = T["v5"].query("slice == 'choose'")["R"]; sr = R.mean() / R.std(); n = len(R); N = 30
    z = NormalDist().inv_cdf; e = 0.5772
    sr0 = np.std(srs, ddof=1) * ((1 - e) * z(1 - 1 / N) + e * z(1 - 1 / (N * np.e)))
    g3, g4 = R.skew(), R.kurt() + 3
    dsr = NormalDist().cdf((sr - sr0) * (n - 1) ** 0.5 / (1 - g3 * sr + (g4 - 1) / 4 * sr * sr) ** 0.5)
    print("DSR v5 choose", {"sr": round(sr, 3), "sr0": round(sr0, 3), "n_sr": len(srs), "dsr": round(dsr, 3)})
    rows = []
    for v, t in T.items():
        for k in (1.0, 2.0):
            if k == 2.0:      # hedge costs doubled; the short leg also re-run at 2x
                import passrun
                spec = {"name": "X2-v0"} if v == "v0" else {"name": "X2-p5d", "size": "tilt_S", "p": {"be_r": 1.5, "part_r": 1.25}}
                t = passrun.run_spec("x2", spec, "design", k=2.0)
            rh, mu, mh = hedge(t, k)
            for name, col, m in (("short", t["R"], mu), ("hedged", rh, mh)):
                tt = t.assign(R=col)
                for risk in (0.25, 1.0):
                    a = lib.score(tt, "x2", "design", risk=risk, halt=False)
                    rows.append(dict(v=v, k=k, leg=name, risk=risk, meanR=a["meanR"], sdR=round(float(col.std()), 3),
                                     ret_yr=a["ret_yr"], dd=a["dd"], ret_dd=round(a["ret_yr"] / a["dd"], 2),
                                     mtmR=round(float(m.sum()), 1), mtm_ddR=round(mdd(m), 1), mtm_ret_dd=round(float(m.sum()) / mdd(m), 2)))
    x = pd.DataFrame(rows); x.to_csv(H / "out/hedge_design.csv", index=False)
    print(x.to_string(index=False))
