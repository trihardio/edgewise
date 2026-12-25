"""Filing Drift, careful form: a sale pays a quarter of the half-spread only when our order is under a quarter of the day's usual closing auction, else the full half-spread. TWM on ProShares' daily values, payouts NOT put back (lower bound)."""
import f3; from f3 import *; import duckdb
R, E = load(); C, C2, a, s = pickle.load(open(ME / "data/f2.pkl", "rb")); DV = np.load(UF / "DV.npy", mmap_mode="r"); AH = ROOT / "scripts/research/round22/us_books_2/data/ah"
n = pd.read_parquet(RS / "round21/etf_flows/data/nav.parquet"); n = n[n.s == "TWM"].copy(); n["d"] = n.d.values.astype("datetime64[D]"); v_ = n.drop_duplicates("d").set_index("d").nav.reindex(days).ffill().values; f_ = np.nan_to_num(np.r_[0, v_[1:] / v_[:-1] - 1]); bad = np.abs(f_ + 2 * iwm) > .04; NV = np.where(bad, -2 * iwm, f_); print("fund values: days replaced", [(str(days[i]), round(float(f_[i]), 2)) for i in np.flatnonzero(bad & M_)], "corr with market price", round(np.corrcoef(NV[M_], TW[M_])[0, 1], 4))
q = duckdb.sql(f"select ticker, cast(t as date) d, max(close*volume) filter (where extract(hour from t)=16 and extract(minute from t)=0) au from read_parquet('{AH}/20*.parquet') group by 1,2").df(); tk = z_names = np.load(UF / "meta.npz")["YS"].astype(str); col = {t: j for j, t in enumerate(tk) if t}; q["j"] = [col.get(t.replace(".", "-"), -1) for t in q.ticker]; q = q[q.j >= 0]; q["t"] = np.searchsorted(days, q.d.values.astype("datetime64[D]")); q = q[q.t < T]
def usual(j, t): x = np.asarray(DV[max(t - 20, 0):t, j], "f8"); x = x[np.isfinite(x)]; return np.median(x) if len(x) >= 10 else np.nan
q["dv"] = [usual(j, t) for j, t in zip(q.j, q.t)]; q["sh"] = q.au.fillna(0) / q.dv; g = q[(q.dv > 0) & (q.dv < 3e6)]; K_ = float(g.sh.median()); print("auction as a share of the usual day, companies under $3m a day: median %.3f, 25%%/75%% %.3f %.3f, n %d; all %.3f" % (K_, *g.sh.quantile([.25, .75]), len(g), q[q.dv > 0].sh.median()))
def charge(rows, acct):
    x = np.full(len(E["i"]), 1.); big = []
    for k, _, H, _n, w in rows: u = usual(int(E["j"][k]), min(int(E["i"][k]) + H, T - 1)) * K_; b_ = not (acct * w <= .25 * u); x[k] = 1. if b_ else .25; big.append(b_)
    return x, np.mean(big)
for nm, rows in (("blend", a), ("simple", s)):
    for cost in (1., 2.):
        H = pickle.load(open(ME / f"data/hc_{nm}_{cost:.0f}.pkl", "rb")); base_ = f3.z[f"{nm}|{cost:.0f}|live"]; r1, v1 = f3.z[f"{nm}|{cost:.0f}|1|rv"]; o = with_choice(r1, v1, H, twm=NV, cost=cost, band=.02); show(f"== {nm} x{cost:.0f} TWM alone, fund values, no payouts", o); diff("v live", o, base_)
        for acc_ in (1e4, 1e5):
            x, big = charge(rows, acc_); r, v, tu, tc, _ = one(R, E, rows, cost, extra=x); y = with_choice(r, v, H, twm=NV, cost=cost, band=.02); y2 = with_choice(r, v, H, twm=TW, cost=cost, band=.02); show(f"${acc_:,.0f} account, {big:.0%} of sales too big for the auction [cost {100*tc[M_].mean()*252:.1f}]", y); diff("v live", y, base_)
            if acc_ == 1e5: show("   with payouts (market prices)", y2)
            if acc_ == 1e5 and cost == 1: pd.DataFrame(dict(date=pd.DatetimeIndex(days[M_]).date, ret=y[M_].round(8))).to_csv(ME / f"returns_corrected_filing_drift_{nm}.csv", index=False); d_ = pd.Series(y[M_], pd.DatetimeIndex(days[M_])); print("   worst day", round(100 * d_.min(), 1), d_.idxmin().date())
        r, v, *_ = one(R, E, rows, cost, sale=.5); show("half of the half-spread at every sale", with_choice(r, v, H, twm=NV, cost=cost, band=.02))
