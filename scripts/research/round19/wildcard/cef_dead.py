"""How much do dead closed-end funds matter? Their NAV history is gone, so run a price-only twin of the book (cheap against its ten closest funds)
on living funds alone and on living plus dead ones (SEC fails-to-deliver closes, 7% a year added for the missing distributions)."""
import duckdb, re, sys; import cef_up as U; from cef_up import *
f = yh.H / "cef_dead.pkl"
if not f.exists():
    F_ = yh.H.parents[1] / "us_factory/data"; c = duckdb.connect(); c.execute("set memory_limit='1200MB'; set threads=2")
    k = c.execute(f"select cusip, arg_max(regexp_replace(sym,'[^A-Z]','','g'),s) sym, any_value(upper(de)) de, count(*) n, median(p) med, max(s) b, min(s) a, arg_max(p,s) last from '{F_}/ftd.parquet' group by 1 having count(*)>=60 and median(p) between 2 and 60").df()
    sp_ = "NUVEEN|BLACKROCK|EATON V|INVESCO|VAN KAMP|PIMCO|MORGAN STANLEY|DWS|DEUTSCHE|PUTNAM|MFS|WESTERN ASSET|LEGG MASON|CLEARBRIDGE|ABERDEEN|ALLIANZ|ALLIANCEB|ADVENT|CALAMOS|COHEN|KAYNE|TORTOISE|FIRST TR|CLAYMORE|GUGGENHEIM|GABELLI|HANCOCK|LMP|MANAGED|NEUBERGER|PIONEER|PRUDENTIAL|RMK|HELIOS|RMR|SOURCE CAP|TCW|TEMPLETON|VOYA|ING |WELLS FARGO|EVERGREEN|DREYFUS|FEDERATED|DELAWARE|MACQUARIE|NFJ|AGIC|HIGHLAND|HYPERION|BROOKFIELD|MLP|CUSHING|SALIENT|GOLDMAN|DOUBLELINE|BABSON|APOLLO|ZWEIG|LIBERTY ALL|ROYCE|SWISS HELV|JAPAN|KOREA|CHINA|INDIA|ASIA|GLOBAL|HIGH INC|HIGH YIELD|MUNI|MUN |INCOME|INSD|QUALITY|EQUITY|SENIOR|FLOATING|CREDIT|TERM|DIVID|ENERGY|STRATEGIC|OPPORT|CONV"
    k = k[k.de.str.contains(sp_) & k.de.str.contains(r"\bFD\b|\bFDS\b|FUND|\bTR\b|TRUST|\bINC\b|PORTF|PTF") & ~k.de.str.contains(r"ETF|ISHARES|INDEX|EXCH|TR II\b|TR I\b|TR IV|PFD|PREF|SPDR|SHARES TR|POWERSH|PROSH|WISDOM|DIREXION|GLOBAL X|REIT|REALTY|BANC|BDC|HLDG|HOLDING|CAPITAL TR|WTS|UNIT|RT |RIGHT|ACQ|CORP|CLASS|TR EXCH|EXCHNG|VAR")]
    k = k[~k.sym.isin([s for s in C.columns])]; c.register("kk", k[["cusip"]]); x = c.execute(f"select f.cusip, f.s, f.p from '{F_}/ftd.parquet' f join kk using(cusip)").df(); t = np.searchsorted(idx.values, x.s.values.astype("datetime64[ns]")) - 1; x = x[t >= 0].assign(d=idx[t[t >= 0]]); P = x.pivot_table(index="d", columns="cusip", values="p", aggfunc="last").reindex(idx)
    z = P.ffill(limit=10); rr = z.pct_change(5, fill_method=None); av = AVG.rolling(5).sum(); cc = rr.corrwith(av); vol = z.pct_change(fill_method=None).std(); keep = (cc > .35) & (vol < .03) & (P.notna().sum() > 60); m_ = k.set_index("cusip"); pd.to_pickle((P.loc[:, keep], m_.loc[P.columns[keep]]), f)
P, I = pd.read_pickle(f); P = P.loc[:, P.columns.isin(I.index[I.b < pd.Timestamp("2026-10-01")])]; I = I.loc[P.columns]; g_ = ~I.de.str.contains(r"COM STK|\bUT\b|SER\b|MTG|MORTG|RESIDENTIAL|CREDIT INC|CAPITAL|ENERGY TR|ROYALTY|LENDING|FINANC|TRANSPORT|PARTNERS|MLP ETN|SOFTWARE|GROUP") & I.de.str.contains(r"\bFD\b|\bFDS\b|FUND|\bTR\b|TRUST|PORTF|PTF"); P, I = P.loc[:, g_.to_numpy()], I[g_]; P.columns = [a + "~" + b[-4:] for a, b in zip(I.sym, P.columns)]
if __name__ == "__main__":
    print("dead funds", P.shape[1], "by last year", I.b.dt.year.value_counts().sort_index().to_dict()); print("sample", I.de.str[:26].sample(8, random_state=1).tolist())
    al = P.ffill().notna() & P.bfill().notna(); Pf = P.ffill().where(al); r2 = (Pf.pct_change(fill_method=None).clip(-.6, .6) + .07 / 252).where(al); fr = P.notna().rolling(3, min_periods=1).max() > 0; u2 = (P.notna().rolling(250, min_periods=60).mean() > .3) & fr & al
    lastm = pd.Series({s: Pf[s].dropna().iloc[-1] / Pf[s].dropna().iloc[-min(120, len(Pf[s].dropna()))] - 1 for s in P}); print("price change in the last 120 sessions of a dead fund: median %.1f%%, worst tenth %.1f%%, below -40%%: %d" % (100 * lastm.median(), 100 * lastm.quantile(.1), (lastm < -.4).sum()))
    def twin(rx, ux):
        mk = rx.where(ux.shift(1, fill_value=False)).mean(axis=1).fillna(0); pq = pd.DataFrame(0., idx, rx.columns); per = idx.to_period("Q")
        for p in per.unique():
            b = np.where(per == p)[0]; a = b[0]
            if a < 260 or idx[a].year < 2010: continue
            w = rx.iloc[a - 250:a]; G = w.columns[(w.notna().sum() > 120) & ux.iloc[a - 60:a].any()]; k = w[G].sub(mk.iloc[a - 250:a], axis=0).rolling(3).sum().corr().to_numpy(copy=True); np.fill_diagonal(k, -9); top = np.argsort(-np.nan_to_num(k, nan=-9), 1)[:, :10]; pq.iloc[b, pq.columns.get_indexer(G)] = np.nanmean(rx.iloc[b][G].fillna(0).to_numpy()[:, top], 2)
        cs = (rx.fillna(0) - pq).cumsum(); d = (cs.rolling(60).mean() - cs).where(ux); return d.sub(d.mean(axis=1), axis=0) * .25
    s = K_.s0 = idx.searchsorted(pd.Timestamp("2011-01-03")); U.m = m
    def go(nm, rx, ux, spx):
        U.Rr, U.SP, U.m = rx.fillna(0).to_numpy(), spx, rx.shape[1]; S = twin(rx, ux); o = []
        for K, lam in ((5, 2.), (10, 2.), (20, 2.)): o.append(stat(book2(S, K, lam, u=ux)[0]))
        x, _, W = book2(S, 10, 2., u=ux, ids=True); share = np.mean([w[m:].sum() for _, w in W]) if rx.shape[1] > m else 0; print(f"{nm:22}", "  ".join("K%d %.1f%% sr %.2f dd %.0f" % (k, a[1], a[0], a[2]) for k, a in zip((5, 10, 20), o)), "| share in dead funds %.0f%%" % (100 * share)); print("   ", yrs(x))
    go("living funds only", r, ok, SP); go("living and dead", pd.concat([r, r2], axis=1), pd.concat([ok, u2], axis=1).fillna(False).astype(bool), np.hstack([SP, np.full((len(idx), P.shape[1]), .004)])); go("dead only", r2, u2, np.full((len(idx), P.shape[1]), .004)) if False else None
