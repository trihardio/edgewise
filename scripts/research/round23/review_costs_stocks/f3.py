"""Filing Drift: TWM for the IWM short, on Yahoo's market prices with real payouts; changed at the close (as tested) and at the next open (as live); other loan costs."""
from f1 import *; import pickle
z = np.load(ME / "data/f2.npz"); d = pd.read_parquet(ME / "data/TWM.parquet").reindex(pd.DatetimeIndex(days)); c, o_, dv = d["Close"].values, d["Open"].values, d["Dividends"].fillna(0).values
TW = np.nan_to_num(np.r_[0, (c[1:] + dv[1:]) / c[:-1] - 1]); TN = np.nan_to_num(np.r_[0, (o_[1:] + dv[1:]) / c[:-1] - 1]); TD = np.nan_to_num((c / o_) - 1)
e = TW + 2 * iwm; print("TWM against -2x IWM: points a year", {int(y): round(float(e[yr == y].sum() * 100), 1) for y in range(2016, 2027)}, "worst day", round(100 * np.abs(e[M_]).max(), 2), "std %.3f" % (100 * e[M_].std()), "missing", int(np.isnan(c[M_]).sum())); print("bills a year", {int(y): round(float(TB[yr == y].sum() * 100), 1) for y in range(2016, 2027)})
sys.argv = ["x"]
def at_open(r, inv, h, s, twm, cost=1., band=.02, borrow=.015):
    """last evening's figures, the change at the open: the night at the old size, the day at the new one"""
    want = h * SIG[s] * inv if h else np.zeros(T); o = r.copy(); a = b_ = 0.; dI = (1 + iwm) / iwo - 1
    for t in range(1, T):
        w = want[t - 1]; idle = max(1 - inv[t - 1], 0); fw = min(w / 2, idle) if twm else 0.; sw = w - 2 * fw; n = a * TN[t] - b_ * (iwo[t] - 1); a1, b1 = a * (1 + TN[t]), b_ * iwo[t]
        if fw != 0 and abs(fw - a1) <= band / 2: fw = a1
        if twm and sw != 0 and abs(sw - b1) <= band: sw = b1
        g = n + fw * TD[t] - sw * dI[t] - .5 * (a + fw) * TB[t] - sw * borrow * cost / 252 - (abs(fw - a1) + abs(sw - b1)) * .0005 * cost; o[t] += g; a, b_ = fw * (1 + TD[t]) / (1 + o[t]), sw * (1 + dI[t]) / (1 + o[t])
    return o
if __name__ == "__main__":
    out = {}
    for nm in ("blend", "simple"):
        for cost in (1., 2.):
            C = pickle.load(open(ME / f"data/hc_{nm}_{cost:.0f}.pkl", "rb")); r, v = z[f"{nm}|{cost:.0f}|1|rv"]; q, w = z[f"{nm}|{cost:.0f}|0.25|rv"]; base_ = z[f"{nm}|{cost:.0f}|live"]; print(f"== {nm} x{cost:.0f}")
            x = with_choice(r, v, C, twm=TW, cost=cost, band=.02); show("TWM alone, at the close", x); diff("v live", x, base_)
            y = with_choice(q, w, C, twm=TW, cost=cost, band=.02); show("TWM + quarter lost at the sale (the claim)", y); diff("v live", y, base_); out[f"{nm}|{cost:.0f}|claim"] = y; out[f"{nm}|{cost:.0f}|twm"] = x
            f = lambda rr, vv, tw, **k: chainB({k_: at_open(rr, vv, *FORMS[k_], tw, cost=cost, **k) for k_ in set(C.values())}, C, rr)
            for bo in (.015, .003):
                a, b_, c_ = f(r, v, False, borrow=bo), f(r, v, True, borrow=bo), f(q, w, True, borrow=bo); show(f"changed at the open, loan {100*bo:.1f}%: IWM short", a); diff("TWM alone v IWM", b_, a); diff("TWM + quarter v live", c_, a); show("     TWM + quarter", c_)
                if bo == .015: out[f"{nm}|{cost:.0f}|open_live"], out[f"{nm}|{cost:.0f}|open_claim"], out[f"{nm}|{cost:.0f}|open_twm"] = a, c_, b_
    np.savez(ME / "data/f3.npz", **out); lab = pd.read_csv(ME.parent / "costs_stocks/returns_filing_drift_cheaper.csv", parse_dates=["date"]).set_index("date")["ret"].reindex(pd.DatetimeIndex(days)).fillna(0).values; show("lab's file", lab); print("corr", np.corrcoef(lab[M_], out["blend|1|claim"][M_])[0, 1])
    print("days when idle money does not cover the fund:", np.mean([(v[M_] * .5 > 1 - v[M_]).mean()]), "invested max", v[M_].max())
