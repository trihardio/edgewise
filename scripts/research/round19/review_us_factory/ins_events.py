"""Own insider-buy events from the raw Form 4 table, own prices from raw Yahoo bars and fails-to-deliver closes, own outcomes. One row per issuer and evening -> data/iev.parquet"""
import duckdb, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
R = Path(__file__).parent; L = R.parent / "us_factory" / "data"; O = R / "data"; HOLD = (3, 5, 10)
c = duckdb.connect(); c.execute("set memory_limit='1GB'; set threads=2; set timezone='America/New_York'"); c.execute("set preserve_insertion_order=false")
days = c.execute(f"select distinct d from '{L}/yh.parquet' where sym='SPY' and d>='2009-01-01' order by d").df().d.values.astype("datetime64[D]"); T = len(days)
if not (O / "fil.parquet").exists():
    # amended filings stay in: that they would be corrected later was not known that evening
    c.execute(f"""copy (select accession_number acc, lpad(any_value(issuer_cik),10,'0') cik, upper(trim(any_value(ticker))) tk, any_value(insider_cik) ins, cast(min(knowledge_date) as date) d, min(event_date) e0, max(event_date) e1,
      sum(shares) sh, sum(shares*price)/nullif(sum(case when price>0 then shares end),0) px, max(shares_owned_after) own, bool_or(is_director) dir, bool_or(is_officer) off, bool_or(is_ten_percent_owner) ten,
      bool_or(regexp_matches(upper(coalesce(primary_role,'')),'CEO|CFO|CHIEF EXEC|CHIEF FIN|PRESIDENT')) top, bool_or(is_10b5_1) plan
      from read_parquet('{L}/ZipLime/data/pit/knowledge_year=*/*.parquet', union_by_name=true) where transaction_code='P' and not is_derivative and amendment_status in ('original','amended') and shares>0 and knowledge_date>='2008-06-01'
      group by 1) to '{O}/fil.parquet'""")
F = c.execute(f"select * from '{O}/fil.parquet' where px>0 and e0 is not null and tk is not null order by cik, d").df(); print("filings", len(F), flush=True)
F["dd"] = F.d.values.astype("datetime64[D]"); F["e0"] = F.e0.values.astype("datetime64[D]"); F["e1"] = F.e1.values.astype("datetime64[D]"); F["i"] = np.searchsorted(days, F.dd.values.astype("datetime64[D]"), side="right") - 1   # last session on or before the filing day
SH = {k: (x.f.values.astype("datetime64[D]"), x.sh.values) for k, x in c.execute(f"""select substr(source_folder,4,10) cik, filed::date f, max(try_cast(val_dec as double)) sh from '{L}/facts/EntityCommonStockSharesOutstanding.parquet'
   where unit='shares' and try_cast(val_dec as double)>1e5 group by 1,2 order by 2""").df().groupby("cik")}
OFF = {k: x.d.values.astype("datetime64[D]") for k, x in c.execute(f"select cik, fd::date d from '{L}/cat.parquet' where form in ('424B5','424B3','424B4','S-1','S-3','424B2') order by 2").df().groupby("cik")}
G = {k: x for k, x in F.groupby("cik")}; keys = sorted(G); out = []
def grid(ix, v): a = np.full(T, np.nan); ok = (ix >= 0) & (ix < T); a[ix[ok]] = v[ok]; return a
for a in range(0, len(keys), 400):
    ks = keys[a:a + 400]; tks = sorted({t for k in ks for t in G[k].tk.dropna()}); c.register("w", pd.DataFrame({"sym": tks}))
    Y = {k: x for k, x in c.execute(f"select sym,d,o,h,l,c,v from '{L}/yh.parquet' where sym in (select sym from w) and d>='2009-01-01'").df().sort_values("d").groupby("sym")}
    f = c.execute(f"select cusip,s,any_value(p) p from '{L}/ftd.parquet' where p>0 and cusip in (select cusip from '{L}/ftd.parquet' where sym in (select sym from w)) group by 1,2").df().sort_values("s"); CU = {k: x for k, x in f.groupby("cusip")}
    m = c.execute(f"select sym,cusip,min(s) a,max(s) b from '{L}/ftd.parquet' where p>0 and sym in (select sym from w) group by 1,2").df(); m["a"], m["b"] = m.a.values.astype("datetime64[D]"), m.b.values.astype("datetime64[D]"); FT = {k: list(zip(x.cusip, x.a.values.astype("datetime64[D]"), x.b.values.astype("datetime64[D]"))) for k, x in m.groupby("sym")}
    for k in ks:
        g = G[k]; syms = [t for t in g.tk.dropna().unique()]; YG = {}
        for s in syms:
            if s in Y: y = Y[s].drop_duplicates("d"); ix = np.searchsorted(days, y.d.values.astype("datetime64[D]")); YG[s] = [grid(ix, y[q].values.astype(float)) for q in "ohlcv"]
        FG = {}
        def ftd(tk, d):      # the CUSIP that traded under this ticker around that day, followed under any later ticker
            q = [x for x in FT.get(tk, []) if x[1] - 40 <= d <= x[2] + 60]
            if not q: return None
            cu = min(q, key=lambda x: max(0, (x[1] - d).astype(int), (d - x[2]).astype(int)))[0]
            if cu not in FG: x = CU[cu]; FG[cu] = grid(np.searchsorted(days, x.s.values.astype("datetime64[D]")) - 1, x.p.values.astype(float))
            return FG[cu]
        for d, z in g.groupby("dd", sort=True):
            i = int(z.i.iloc[0]); d = np.datetime64(d, "D")
            if d < np.datetime64("2010-01-01") or i + 1 >= T or i < 70: continue
            w = g[(g.i > i - 21) & (g.dd <= d)]
            if float((w.sh * w.px).sum()) < 5e4: continue
            tk = z.tk.iloc[-1]; lo, hi = i - 65, min(i + 45, T); W = slice(lo, hi); n = i - lo      # W[n] is the last close known
            fg = ftd(tk, d); fp = fg[W] if fg is not None else np.full(hi - lo, np.nan); y = None; best = 0
            for s, q in YG.items():
                b = np.isfinite(q[3][W]) & np.isfinite(fp); b[n + 1:] = False
                if b.sum() >= 5:
                    ra = fp[b] / q[3][W][b]; m = np.median(ra); ag = np.mean(abs(ra / m - 1) < .03)
                    if ag > .8 and b.sum() > best: best = b.sum(); y = [q[0][W] * m, q[1][W] * m, q[2][W] * m, q[3][W] * m, q[4][W] / m]
                elif s == tk and best == 0 and y is None and np.isfinite(q[3][W][: n + 1]).sum() > 20: y = [q[0][W], q[1][W], q[2][W], q[3][W], q[4][W]]      # no fails to check against: the 7% price test below decides
            if y is not None: o, h, l, cl, v = y; src = 1
            else: cl = fp; h = l = cl; o = np.full(hi - lo, np.nan); v = np.full(hi - lo, np.nan); src = 0
            ca = pd.Series(cl).ffill(limit=5).values; p = ca[n]
            if not p >= 2: continue
            e0, e1 = np.searchsorted(days, np.datetime64(z.e0.min(), 'D')) - lo, np.searchsorted(days, np.datetime64(z.e1.max(), 'D'), side="right") - lo; sl = slice(max(e0, 0), max(min(e1, n + 1), 1)); lo_, hi_ = np.nanmin(np.r_[l[sl], np.nan]), np.nanmax(np.r_[h[sl], np.nan]); px = np.average(z.px, weights=z.sh)
            if not (np.isfinite(lo_) and lo_ * .93 <= px <= hi_ * 1.07): continue
            s = SH.get(k); q = np.searchsorted(s[0], d, side="right") - 1 if s is not None else -1; mc = p * s[1][q] if q >= 0 else np.nan
            dvv = (cl * v)[n - 19: n + 1]; dv20 = np.nanmedian(dvv) if np.isfinite(dvv).sum() >= 10 else np.nan
            lc, et = np.log(cl), (np.log(h) + np.log(l)) / 2; xx = (lc[:-1] - et[:-1]) * (lc[:-1] - et[1:]); hs = np.sqrt(max(4 * np.nanmean(xx[max(n - 60, 0):n]), 0)) / 2 if src and np.isfinite(xx[:n]).sum() > 20 else np.nan
            r = {"cik": k, "tk": tk, "d": d, "i": i, "src": src, "p": p, "mc": mc, "dv20": dv20, "hs": hs, "val": float((w.sh * w.px).sum()), "vald": float((z.sh * z.px).sum()), "n": w.ins.nunique(), "noff": w.ins[w.off | w.dir].nunique(), "ndir": w.ins[w.dir].nunique(), "nofc": w.ins[w.off].nunique(), "top": bool(w.top.any()), "ten": bool(w.ten.any()),
                 "stake": float(((z.sh / (z.own - z.sh).clip(lower=1)).clip(upper=5) * z.sh).sum() / z.sh.sum()) if z.own.notna().any() else np.nan, "plan": bool(z.plan.fillna(False).any()), "lag": int((d - np.datetime64(z.e1.max(), 'D')).astype(int)),
                 "new": not ((g.dd < z.e0.min()) & (g.dd > d - np.timedelta64(365, 'D'))).any(), "nnew": z.ins[~z.ins.isin(g.ins[(g.dd < d) & (g.dd > d - np.timedelta64(365, 'D'))])].nunique(), "prem": p / px - 1}
            of = OFF.get(k); q = np.searchsorted(of, d, side="right") - 1 if of is not None else -1; r["offer"] = min(int((d - of[q]).astype(int)), 999) if q >= 0 else 999
            for m in (1, 5, 21, 60): r[f"r{m}"] = p / ca[n - m] - 1 if n >= m else np.nan
            lr = np.diff(np.log(ca[max(n - 60, 0): n + 1])); r["sd"] = np.nanstd(lr); r["dh"] = p / np.nanmax(ca[: n + 1]) - 1
            # fill: next open, or for a name with no open the first printed close inside three sessions
            en = n + 1
            if en < hi - lo and np.isfinite(o[en]) and np.isfinite(cl[en]): fpz, op = o[en], 1
            else:
                op = 0
                while en < min(n + 4, hi - lo) and not np.isfinite(cl[en]): en += 1
                fpz = cl[en] if en < min(n + 4, hi - lo) else np.nan
            r.update(ent=lo + en if np.isfinite(fpz) else -1, op=op, f=fpz, gap=fpz / p - 1)
            for hh in HOLD:
                x = en + hh - op; r[f"x{hh}"] = lo + x; pth = cl[en: min(x + 1, hi - lo)] if np.isfinite(fpz) else np.array([np.nan]); last = pd.Series(pth).ffill().values
                r[f"y{hh}"] = last[-1] / fpz - 1 if np.isfinite(fpz) and x < hi - lo else np.nan; r[f"m{hh}"] = int(np.isnan(cl[x:hi - lo]).all()) if i + 45 <= T and x < hi - lo else 0      # m: no print at all from the exit day on
            r["path"] = (np.pad(pd.Series(cl[en: en + 11]).ffill().values / fpz, (0, max(0, 11 - len(cl[en: en + 11]))), constant_values=np.nan)).astype("f4").tolist() if np.isfinite(fpz) else None
            out.append(r)
    print(a, len(out), flush=True)
pd.DataFrame(out).to_parquet(O / "iev.parquet")
