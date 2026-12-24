"""Filing Drift (round 20) with an earlier fill. Tables, scores.
times          -> acceptance second of each report, data/times.parquet
build <v> ...  -> data/ev_<v>.npz: base = round 20 (close of the session after the filing day), qc / qo = first close / first auction after the report was accepted,
                  pc / po = the same after the earnings release when that came first (all figures of the report taken as known: an UPPER BOUND, not a strategy)
score <v> <facts>  facts = full | pr (only figures a release usually has) -> data/sc_<v>_<facts>.npz: 12 walk-forward models as in round 20, one seed"""
import sys; from pathlib import Path
H0 = Path(__file__).resolve().parent; UF = H0.parents[1] / "round20/us_fundamentals"; sys.path.insert(0, str(UF)); DD = H0 / "data"
from lib import *
import gbm
np.seterr(all="ignore"); HS_ = (10, 21, 42)
def base():
    z = np.load(UF / "data/evt2.npz"); return z, [str(x) for x in z["names"]]
def release(a, j, late):
    """first session that opens after the last item 2.02 release that belongs to this report (10 days after the period's end or later, no later than the report itself), its k8 row, else -1"""
    k = duckdb.sql(f"select j,k,an,et from '{ME.parent}/us_text/data/k8.parquet' where k>0 and not am and items like '%2.02%' order by j,k,et").df(); key = k.j.values.astype("i8") * 10000 + k.k.values
    i = np.searchsorted(key, j.astype("i8") * 10000 + a + 1, side="right") - 1; i0 = np.maximum(i, 0); kk = np.where((i >= 0) & (k.j.values[i0] == j), k.k.values[i0], -1)
    pe = days[a] - np.nan_to_num(late, nan=0).astype(int); ok = (kk >= 1) & np.isfinite(late) & ((days[np.minimum(np.maximum(kk, 0), T - 1)] - pe).astype(int) >= 10); return np.where(ok, kk, -1), np.where(ok, i0, -1), k
def mats(J):
    R = np.zeros((T, len(J)), "f4"); src = arr("R")
    for q, s in enumerate(J):
        r = np.nan_to_num(np.array(src[:, s])); L_ = LAST[s]
        if END[s] == 2 and L_ < T - 1: r[L_ + 1] = -.5
        R[:, q] = np.log1p(np.maximum(r, -.99))
    return R, np.vstack([np.zeros((1, len(J)), "f4"), np.cumsum(R, 0, dtype="f8").astype("f4")])
def first(ts, lag=30):
    """first auction after a New York timestamp, with `lag` minutes to read the filing: (session, is it the open). Closing orders until 15:55."""
    t = pd.Series(pd.to_datetime(ts)); good = t.notna().values; d = t.values.astype("datetime64[D]"); m = (t.dt.hour * 60 + t.dt.minute).fillna(0).values; s = np.searchsorted(days, d); trad = (s < T) & (days[np.minimum(s, T - 1)] == d)
    mid, after = trad & (m + lag >= 570) & (m + lag < 955), trad & (m + lag >= 955); return np.where(good, np.where(after, s + 1, s), T + 9), good & ~mid
def build(which):
    z, nm = base(); a, j, mc, X = z["a"].astype(int), z["j"], z["mc"], z["X"]; ix = {n: q for q, n in enumerate(nm)}; kk, row, k8 = release(a, j, X[:, ix["f_late"]]); pe = days[a] - np.nan_to_num(X[:, ix["f_late"]]).astype(int)
    tq = pd.read_parquet(DD / "times.parquet").et.values; sq, oq = first(tq); tr8 = np.where(kk > 0, k8.et.values[np.maximum(row, 0)].astype("datetime64[s]"), np.datetime64("NaT")); sp, op_ = first(tr8); SP = np.where(kk > 0, np.maximum(sp, kk), T + 9); op_ = np.where(SP > sp, True, op_)
    bs = a + 1; oq = np.where(sq >= bs, ~np.isnat(tq), oq); sq = np.minimum(sq, bs)                       # never later than round 20's own fill, whose morning auction is possible too
    J = np.unique(j); c = np.searchsorted(J, j); R, C = mats(J); I = np.r_[0, np.cumsum(np.log1p(etf("IWM")))]; hi = pd.DataFrame(C[1:]).rolling(252, min_periods=120).max().values.astype("f4"); sd = pd.DataFrame(R).rolling(60, min_periods=30).std().values.astype("f4"); del R
    MCd, Pd, DVd, Od = arr("MC"), arr("P"), arr("DV20"), arr("O"); lk = lambda M, x: np.array([M[p, q] for p, q in zip(x, j)], "f8"); all8 = duckdb.sql(f"select j,k,items from '{ME.parent}/us_text/data/k8.parquet' where k>0 and not am order by j,k").df()
    lastc = np.minimum(LAST[j] + 1, T - 1); prel = np.full(len(a), np.nan); s_ = np.lexsort((a, j)); L = np.where(kk > 0, (days[np.minimum(np.maximum(kk, 0), T - 1)] - pe).astype(float), X[:, ix["f_late"]]); same = np.r_[np.zeros(4, bool), j[s_][4:] == j[s_][:-4]]; prel[s_] = np.where(same, L[s_] - np.r_[np.zeros(4), L[s_][:-4]], np.nan)
    no = np.zeros(len(a), bool); ec, eo = SP < sq, SP * 2 + ~op_ < sq * 2 + ~oq                          # the release gives an earlier close / auction than the report
    V = {"base": (bs, no, no), "qc": (sq, no, no), "qo": (sq, oq, no), "pc": (np.where(ec, SP, sq), no, ec), "po": (np.where(eo, SP, sq), np.where(eo, op_, oq), eo)}
    for v in which:
        s, opn, e = V[v]; s = np.clip(s, 261, T - 1).astype(int); p = s - 1; mv = p != a; Y = X.copy(); tr = lambda x, y: C[y + 1, c] - C[np.maximum(x, 0) + 1, c]
        m, P = lk(MCd, p), lk(Pd, p); m = np.where(np.isfinite(m), m, mc); dv = lk(DVd, p); put = lambda n, x: Y.__setitem__((mv, ix[n]), np.asarray(x, "f4")[mv])
        if mv.any():
            for n, d in (("m_r1", 1), ("m_r5", 5), ("m_r21", 21), ("m_r63", 63), ("m_r126", 126)): put(n, tr(p - d, p))
            put("m_r12_1", tr(p - 252, p - 21)); put("m_x5", tr(p - 5, p) - (I[p + 1] - I[p - 4])); put("m_hi52", C[p + 1, c] - hi[p, c]); put("m_sd60", sd[p, c]); put("m_mc", np.log(m)); put("m_turn", dv / m)
            f = mc / m; debt, cash = np.nan_to_num(X[:, ix["v_debtp"]]) * mc, np.nan_to_num(X[:, ix["v_cashp"]]) * mc; ev0, ev1 = np.maximum(mc + debt - cash, .1 * mc), np.maximum(m + debt - cash, .1 * m)
            for n in nm:
                if n.startswith("v_"): put(n, X[:, ix[n]] * (ev0 / ev1 if n in ("v_gpev", "v_oiev") else f))
            put("f_late", np.where(e, (days[p] - pe).astype(float), X[:, ix["f_late"]])); put("f_dlate", np.where(e, prel, X[:, ix["f_dlate"]])); known = (kk > 0) & (kk <= p + 1); lr = lambda x, y: tr(x, y) - (I[y + 1] - I[np.maximum(x, 0) + 1]); nn = np.full(len(a), np.nan)
            put("g_age", np.where(known, p + 1 - kk, nn)); put("g_since", np.where(known & (kk < p), lr(np.minimum(np.maximum(kk, 0), p), p), nn)); put("g_rx", np.where(known & (kk <= p), lr(np.maximum(kk, 1) - 1, np.minimum(np.maximum(kk, 1), p)), nn))
            for n, g in [("g_n8k", all8)] + [("g_" + it, all8[all8["items"].str.contains(it, regex=False)]) for it in ("3.02", "5.02", "1.01", "8.01", "7.01")]:
                ky = np.sort(g.j.values.astype("i8") * 10000 + g.k.values); w = j.astype("i8") * 10000; put(n, np.searchsorted(ky, w + p + 1, side="right") - np.searchsorted(ky, w + p - 62))
        O_ = lk(Od, s); opn = opn & np.isfinite(O_) & (O_ > .5) & (O_ < 2) & (SRC[j] == 1); g0 = np.where(opn, 1 / O_, 1.); o = {}      # O = open / close of the day; dead names have no opens and wait for the close
        for H in HS_ + (5, 63):
            x1 = np.minimum(np.minimum(s + H, T - 1), np.maximum(lastc, s)); o[f"y{H}"] = np.where(s + H <= T - 1, g0 * np.exp(C[x1 + 1, c] - C[s + 1, c]) - np.exp(I[x1 + 1] - I[s + 1]), np.nan).astype("f4")
        o["gain"] = (np.log(g0) + tr(s, np.minimum(a + 1, T - 1)) - (I[np.minimum(a + 1, T - 1) + 1] - I[s + 1])).astype("f4")          # move against IWM between this fill and round 20's fill
        t = DD / f"ev_{v}.tmp.npz"; np.savez(t, X=Y, names=np.array(nm), a=p, a0=a, j=j, mc=m, px=np.where(np.isfinite(P), P, z["px"]), e=e, row=np.where(e, row, -1), opn=opn, g0=g0.astype("f4"), hs=z["hsc"], **o); t.rename(DD / f"ev_{v}.npz")
        b = (mc >= 5e7) & (mc < 3e8) & (yr[a] >= 2014); print(v, "bought on the release", e[b].mean().round(3), "at an open", opn[b].mean().round(3), "sessions earlier than round 20", {q: round(float((np.minimum(a - p, 6)[b] == q).mean()), 2) for q in range(0, 7)}, "gain", np.nanmean(o["gain"][b]).round(4), flush=True)
    if "base" in which: k8.assign(r=np.arange(len(k8))).iloc[np.unique(row[row >= 0])].to_parquet(DD / "releases.parquet")
def times():
    """New York acceptance second of each report -> data/times.parquet, in the row order of evt2.npz"""
    z, nm = base(); a, j = z["a"].astype(int), z["j"]; c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2; set TimeZone='America/New_York'"); c.register("cc", pd.DataFrame({"cik": ciks[np.unique(j)].astype(str), "j": np.unique(j)}))
    q = c.execute(f"""select j, accession_number an, min(accepted_at)::timestamp et, min(greatest(accepted_at::date,filed_date::date)) ad, min(form) form from read_parquet('{UF}/data/wide/*.parquet') join cc using(cik) where form in ('10-K','10-Q','10-KT','10-QT') group by 1,2""").df()
    q["a"] = np.searchsorted(days, q.ad.values.astype("datetime64[D]")); q = q.sort_values(["j", "a", "et"]).drop_duplicates(["j", "a"]); r = pd.DataFrame({"j": j, "a": a}).merge(q, on=["j", "a"], how="left"); assert len(r) == len(a); h = pd.to_datetime(r.et); m = h.dt.hour * 60 + h.dt.minute
    r[["et", "an", "form"]].to_parquet(DD / "times.parquet"); print("no time", h.isna().mean().round(3), "before 9:00", (m < 540).mean().round(3), "9:00-15:25", ((m >= 540) & (m < 925)).mean().round(3), "15:25-17:30", ((m >= 925) & (m <= 1050)).mean().round(3), "later", (m > 1050).mean().round(3), flush=True)
NOPR = "cfp fcfp repp divp issp rdp sbcp nrep cfoa fcfa cbop acc pacc capxa dcapx ndi da sbca dcfoa qdcfo suc qdtax etr rda rds intc dgw".split()
def rel(p, a):
    """share of the previous 250 sessions' scores below this one"""
    o = np.full(len(p), np.nan, "f4"); s = np.argsort(a, kind="stable"); A, Q = a[s], p[s]
    for x in np.unique(A[np.isfinite(Q)]):
        i, h = np.searchsorted(A, x - 250), np.searchsorted(A, x); w = np.sort(Q[i:h][np.isfinite(Q[i:h])]); z = slice(h, np.searchsorted(A, x, side="right"))
        if len(w) > 800: o[s[z]] = np.searchsorted(w, Q[z]) / len(w)
    return o
def score(v, facts, seeds=1):
    e = np.load(DD / f"ev_{v}.npz"); X, a, nm = e["X"], e["a"].astype(int), [str(x) for x in e["names"]]; Y = yr[np.minimum(a + 1, T - 1)]; out = {}; drop = {p + n for n in NOPR for p in ("f_", "v_")} if facts == "pr" else set()
    for H in HS_:
        y = np.clip(e[f"y{H}"], -.9, 2); qn = a // 63; mu, sd = (pd.Series(y).groupby(qn).transform(g).values for g in ("mean", "std")); t = np.clip((y - mu) / sd, -3, 4)
        for fs in ("all", "acct"):
            k = [q for q, n in enumerate(nm) if n not in drop and (fs == "all" or n[:2] in ("f_", "v_") or n == "m_mc")]; pg, pr = np.full(len(a), np.nan, "f4"), np.full(len(a), np.nan, "f4")
            for yy in range(2014, 2027):
                te = np.flatnonzero(Y == yy); f = np.searchsorted(yr, yy); tr = np.flatnonzero((a + 1 + H < f) & np.isfinite(t)); B, E = gbm.bins(X[tr][:, k]); bt = gbm.bins(X[te][:, k], E)[0]
                pg[te] = np.mean([gbm.predict(bt, gbm.fit(B, t[tr].astype("f4"), seed=z)) for z in range(1, seeds + 1)], 0); zz = lambda b_: np.where(b_ > 0, (b_.astype("f4") - 16) / 16, 0).T; A = zz(B); G = A.T @ A / len(tr); pr[te] = zz(bt) @ np.linalg.solve(G + .1 * np.eye(len(k)) * np.trace(G) / len(k), A.T @ t[tr] / len(tr)); del A, B
            out[f"{H}{fs}g"], out[f"{H}{fs}r"] = rel(pg, a), rel(pr, a)
    grand = rel(np.where(np.isfinite(np.stack(list(out.values()))).all(0), np.nansum(np.stack(list(out.values())), 0), np.nan), a); np.savez(DD / f"sc_{v}_{facts}.npz", grand=grand, **out); show(e, grand, f"{v} {facts}")
def show(e, g, tag):
    a, mc = e["a"].astype(int), e["mc"]; b = (mc >= 5e7) & (mc < 3e8) & (e["px"] >= 2) & (e["hs"] < .015) & (yr[a] >= 2016); ee = e["e"]
    for th in (.97, .98, .99):
        k = b & (g > th); f = lambda m, c: f"{np.nanmean(np.clip(e[c][m], -1, 5)) * 100:.2f}" if m.any() else "-"
        print(f"{tag} >{th} n {k.sum()} y10 {f(k, 'y10')} y21 {f(k, 'y21')} y42 {f(k, 'y42')} moved before round 20's fill {f(k, 'gain')} | bought on the release n {(k & ee).sum()} y21 {f(k & ee, 'y21')} moved {f(k & ee, 'gain')} | on the report n {(k & ~ee).sum()} y21 {f(k & ~ee, 'y21')} moved {f(k & ~ee, 'gain')}", flush=True)
if __name__ == "__main__":
    c_ = sys.argv[1]
    if c_ == "build": build(sys.argv[2:])
    elif c_ == "times": times()
    else: score(sys.argv[2], sys.argv[3], 3 if sys.argv[3].endswith("3") else 1)          # full3 = three seeds, as the live models
