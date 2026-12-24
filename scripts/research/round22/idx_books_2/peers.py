"""New idea: reports of the same industry that came first. A company that has not yet reported this season: what did its industry peers say, and does the stock follow? Numbers and upload times from round 21's 15,103 reports; nobody read them across companies."""
from veto import *
e = pd.read_parquet(RR / "round21/idx_reports/data/events.parquet"); pos = {n: j for j, n in enumerate(s.names)}; e = e[e.code.isin(pos) & e.time.notna()].copy(); e["t"] = s.days.searchsorted(pd.DatetimeIndex(e.time).normalize()); e = e[e.t < T - 3].sort_values(["t", "code"]).reset_index(drop=True); e["j"] = e.code.map(pos)
ind = [c for c in e.columns if c in ("sector", "kind", "Sector", "EntityMainIndustry")]; print("industry columns", {c: e[c].nunique() for c in ind}); print(e[ind[0]].value_counts().head(14).to_dict())
Cl = np.asarray(s.a["F"], "float64"); mk = np.where(pool, np.nan_to_num(np.vstack([np.zeros((1, N)), Cl[1:] / Cl[:-1] - 1])), np.nan); mkt = np.nancumsum(np.nanmean(np.clip(mk, -.35, .35), 1)); e["react"] = [np.clip(Cl[min(a + 2, T - 1), j] / Cl[max(a - 1, 0), j] - 1, -.5, .5) - (mkt[min(a + 2, T - 1)] - mkt[max(a - 1, 0)]) for a, j in zip(e.t, e.j)]
e["g"] = e.g_np.clip(-1, 1); e["gs"] = e.g_sales.clip(-1, 1)
def peers(col, lag=0, days_=25, least=2):
    """T x N: mean of col over peers that filed in the last days_ sessions, only for companies whose own report of that season is not in yet; own industry mean minus the all-company mean of the same window"""
    m = np.full((T, N), np.nan, "float32"); q = e[e[col].notna() & e[key].notna()]; tt = q.t.to_numpy() + lag; jj = q.j.to_numpy(); v = q[col].to_numpy(float); ks = q[key].to_numpy(); qq = q.q.to_numpy(); own = e[e[key].notna()].groupby("j")[key].last(); members = own.groupby(own).groups; seen = {}
    ql = {}                                                          # latest quarter filed by each company, by session
    i0 = 0; last = np.zeros(N); order_ = np.argsort(tt, kind="stable"); tt, jj, v, ks, qq = tt[order_], jj[order_], v[order_], ks[order_], qq[order_]; et, ej, eq = e.t.to_numpy(), e.j.to_numpy(), e.q.to_numpy(); p = 0
    for t_ in range(s.at("2019-06-01"), T):
        while p < len(et) and et[p] <= t_: last[ej[p]] = max(last[ej[p]], eq[p]); p += 1
        a, b = np.searchsorted(tt, t_ - days_, side="right"), np.searchsorted(tt, t_, side="right")
        if b - a < 10: continue
        w = pd.DataFrame(dict(k=ks[a:b], v=v[a:b], q=qq[a:b])); Q = w.q.mode().iloc[0]; w = w[w.q == Q]; al = w.v.mean(); g_ = w.groupby("k").v.agg(["mean", "size"])
        for k_, (mm, c) in zip(g_.index, g_.to_numpy()):
            if c < least or k_ not in members: continue
            mem = np.asarray(members[k_]); mem = mem[last[mem] < Q]; m[t_, mem] = mm - al
    return m
def fwd_gap(m, hi, h=20):
    """names over (under) hi against the other tradable names with a value, h sessions from the next open, non-overlapping t"""
    f = np.full((T, N), np.nan); f[:-h - 1] = O[h + 1:] / O[1:-h] - 1; f = np.where(pool & np.isfinite(m), np.clip(f, -.7, 1.5), np.nan); k = m > hi if hi > 0 else m < hi; a = np.nanmean(np.where(k, f, np.nan), 1); c = np.nanmean(np.where(~k, f, np.nan), 1); x = pd.Series(a - c, s.days).dropna(); y = x.groupby(x.index.year).mean() * 100
    return f"names a day {np.nansum(k & np.isfinite(f), 1)[np.isfinite(a)].mean():.1f}, days {len(x)}, gap {100 * x.mean():+.2f}% t {x.mean() / x.std() * (len(x) / h) ** .5:+.1f} {y.round(1).to_dict()}"
n = 0; import warnings; warnings.filterwarnings("ignore")
for key in ["sector"]:
    for col, lag, cuts in (("g", 0, (.15, -.15, .3, -.3)), ("gs", 0, (.08, -.08)), ("react", 2, (.02, -.02, .04, -.04))):
        m = peers(col, lag)
        for c in cuts:
            for h in (10, 20): print(f"{key} {col:5s} {'over' if c > 0 else 'under'} {c:+.2f} {h}d: {fwd_gap(m, c, h)}", flush=True); n += 1
        np.save(ME / f"data/peer_{key}_{col}.npy", m)
trials("peers", n, "industry peers' reports before one's own")
