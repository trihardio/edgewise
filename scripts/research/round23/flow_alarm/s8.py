"""(1) The alarm on the six real books, 2022 to 21 December 2026: days out, and the account with and without it. (2) The alarm for all 68 paper accounts: how often it stops a living book in 1 and 3 years, how fast it stops a dead one, and what is lost until then."""
from s7 import *; import json
def real():
    X = R[N6][:"2026-12-21"]; X = X["2016":]; rows = []; r = X.fillna(0).to_numpy(np.float32); av = X.notna().to_numpy(); yrs = X.index.year; W = WS[2.]
    for nm, f, k in (("never", None, {}), ("fall 0.75", Q.fall, dict(k=.75)), ("fall 1.0", Q.fall, dict(k=1.)), ("fall 1.25", Q.fall, dict(k=1.25)), ("chance 0.35", Q.bayes, dict(die=.2, revive=.1, out=.35, back=.26)), ("chance 0.45", Q.bayes, dict(die=.2, revive=.1, out=.45, back=.34)), ("chance 0.55", Q.bayes, dict(die=.2, revive=.1, out=.55, back=.41))):
        on = np.ones(r.shape, bool)
        if f is not None:
            for j in range(6): a = av[:, j]; on[a, j] = f(r[a][None, :, j], PLAN[j] / 365, -FEE[j] / 365, **k)[0]
        m = X.index >= "2022"; t0 = []
        for fc in (1., 2.):
            B = WS[fc][63]; hv = av[m]; w = B * hv; g = (w * on[m] * r[m]).sum(1) + ((w * ~on[m]) / np.where(cr, fc, 1.)).sum(1) * BILL - np.abs(np.diff(on[m].astype(float), axis=0, prepend=on[m][:1].astype(float))) @ (CO * B); e = np.cumprod(1 + g); t0 += [100 * (e[-1] ** (365 / len(g)) - 1), 100 * (1 - e / np.maximum.accumulate(e)).max(), sh(g)]
        rows.append([nm, *np.round(t0, 2), " ".join(f"{100*(~on[m][:, j][av[m][:, j]]).mean():.0f}" for j in range(6)), " ".join(str(int((np.diff(on[av[:, j], j].astype(int)) < 0).sum())) for j in range(6)), " ".join(f"{'in' if on[-1, j] else 'OUT'}" for j in range(6)), " ".join(f"{(np.nansum(np.where(~on[m][:, j], r[m][:, j], 0)) * 100):+.0f}" for j in range(6))])
    t = pd.DataFrame(rows, columns=["rule", "yr_1x", "dd_1x", "sh_1x", "yr_2x", "dd_2x", "sh_2x", "pct_days_out", "stops_since_2016", "today", "missed_pct"]); print(N6); print(t.to_string(index=False)); t.to_csv(D / "s8_real.csv", index=False)
def many():
    sys.path.insert(0, str(ME.parent / "paper_gap_2")); import accounts as ac; TS = ac.load(); pdp = pd.read_csv(ME.parent / "paper_gap_2/pass_drop.csv").set_index("account"); rd = pd.read_csv(ME / "readings.csv").set_index("account"); g = np.random.default_rng(8); rows = []; NQ, TT = 1500, 1095
    for a, v in pdp.iterrows():
        x = TS[a].dropna(); x = x[(x.index >= "2021-12") & (x.index <= "2026-11-30")].asfreq("D").fillna(0).to_numpy(); x = x - x.mean(); s = v.swings_pct_a_year / 1910.5; x = x / max(x.std(), 1e-9) * s; i = (g.integers(0, len(x), (NQ, TT // 21 + 1))[:, :, None] + np.arange(21)).reshape(NQ, -1)[:, :TT] % len(x); m1, m0 = v.planned_return_pct_a_year / 36500, -rd.loc[a, "cost"] / 36500; o = [a, v.planned_return_pct_a_year, v.swings_pct_a_year]
        L = (x[i] + m1).astype(np.float32); Z = (x[i] + m0).astype(np.float32)
        for f, k in ((Q.fall, dict(k=1.)), (Q.bayes, dict(die=.2, revive=.1, out=.45, back=.34))):
            al, de = f(L, m1, m0, **k), f(Z, m1, m0, **k); w = np.where((~de).any(1), np.argmax(~de, 1), 9999); o += [round(100 * (~al[:, :365]).any(1).mean()), round(100 * (~al).any(1).mean()), round(100 * (~al).mean()), int(np.median(w)), round(100 * (w <= 365).mean())]
        rows.append(o)
    C = ["account", "plan", "swing"] + [f"{r}_{c}" for r in ("fall", "chance") for c in ("live_stopped_1y", "live_stopped_3y", "live_days_out", "dead_days", "dead_seen_1y")]; t = pd.DataFrame(rows, columns=C); t.to_csv(D / "s8_accounts.csv", index=False); t["sr"] = t.plan / t.swing; t["group"] = pd.cut(t.sr, [-1, .3, .6, .9, 9]); print(t.groupby("group")[C[3:]].median().T.to_string()); print(t.group.value_counts().to_dict())
if __name__ == "__main__": real(); many()
