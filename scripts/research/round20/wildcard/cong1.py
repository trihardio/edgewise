"""Share trades of US Congress members, counted from the day the report was filed. Excess over the stock's own size group and over IWM; t by entry day."""
import sys; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "us_text")); import base as B; from base import *
C = HERE / "data/cong"; HZ = (1, 5, 21, 63, 126)
def load():
    f = C / "ev.parquet"
    if f.exists(): return pd.read_parquet(f)
    t = pd.read_parquet(C / "all.parquet"); t = t[(t.source_form == "ptr") & t.superseded_by.isna() & t.ticker.notna() & t.filing_date.notna() & t.transaction_type.isin(["purchase", "sale_full", "sale_partial"])]
    t["tk"] = t.ticker.str.replace("[^A-Z]", "", regex=True); t["fd"] = pd.to_datetime(t.filing_date); t["td"] = pd.to_datetime(t.transaction_date, errors="coerce"); t = t[(t.fd >= "2012-01-01")]; t["lag"] = (t.fd - t.td).dt.days
    m = duckdb.sql(f"select cik, regexp_replace(tk,'[^A-Z]','','g') tk, min(a)::date a, max(b)::date b, sum(n) n from '{F}/tk.parquet' group by 1,2").df(); m["a"] = pd.to_datetime(m.a); m["b"] = pd.to_datetime(m.b); m = m[m.cik.isin(JX)]
    u = t[["tk", "fd"]].drop_duplicates().merge(m, on="tk"); u["d"] = np.maximum(0, np.maximum((u.a - u.fd).dt.days, (u.fd - u.b).dt.days)); u = u[u.d <= 400].sort_values(["d", "n"], ascending=[True, False]).drop_duplicates(["tk", "fd"]); t = t.merge(u[["tk", "fd", "cik"]], on=["tk", "fd"], how="left"); print("rows", len(t), "mapped", t.cik.notna().mean().round(3), "unmapped top", t[t.cik.isna()].tk.value_counts().head(12).to_dict())
    t = t[t.cik.notna()].copy(); t["j"] = t.cik.map(JX); t["k"] = after_date(t.fd); t["buy"] = t.transaction_type == "purchase"; t["amt"] = t.min_amount_usd.fillna(1000); t["opt"] = t.is_option.fillna(False) | (t.asset_category == "option")
    g = t.groupby(["j", "k", "buy", "bioguide_id", "chamber", "party", "opt"], dropna=False).agg(amt=("amt", "sum"), n=("id", "size"), lag=("lag", "median"), owner=("owner", "first"), name=("member_name", "first"), full=("transaction_type", lambda s: (s == "sale_full").mean()), td=("td", "max"), ot=("option_type", "first")).reset_index()
    e = features(g, hs=HZ); e.to_parquet(f); return e
def ln(g, n, sg=1):
    s = [];
    for h in HZ: a = tstat(sg * g[f"g{h}"], g.k); b = tstat(sg * g[f"x{h}"], g.k); s.append(f"{h}d {100*a[0]:+.2f}({a[1]:+.1f})/{100*b[0]:+.1f}")
    print(f"{n:30s} n {len(g):6d} d {g.k.nunique():4d} " + " ".join(s))
if __name__ == "__main__":
    e = load(); print("days end", days[-1], len(e)); st = e[~e.opt]; b, s = st[st.buy], st[~st.buy]; print("excess over own size group (t) / over IWM"); ln(b, "buys"); ln(s, "sales")
    for nm, g in (("buys", b), ("sales", s)):
        for c in ("house", "senate"): ln(g[g.chamber == c], f"{nm} {c}")
        for c in ("Democrat", "Republican", "D", "R"): 
            if (g.party == c).any(): ln(g[g.party == c], f"{nm} {c}")
        for lo in (15001, 50001, 250001, 1000001): ln(g[g.amt >= lo], f"{nm} >= {lo}")
        ln(g[g.lag <= 7], f"{nm} told within 7 days"); ln(g[(g.lag > 7) & (g.lag <= 30)], f"{nm} 8-30 days"); ln(g[(g.lag > 45) & (g.lag < 400)], f"{nm} late > 45 days")
        for a, z in ((0, 5e8), (5e8, 2e9), (2e9, 1e10), (1e10, 1e11), (1e11, 1e14)): ln(g[(g.mc >= a) & (g.mc < z)], f"{nm} cap {a/1e9:.1f}-{z/1e9:.0f}bn")
        ln(g[g.amt * 1000 > g.mc.clip(1e8)], f"{nm} big against cap")
    for y in range(2012, 2027): ln(b[b.y == y], f"buys {y}")
    o = e[e.opt]; ln(o[o.buy], "option buys"); ln(o[~o.buy], "option sales")
    c = b.sort_values("k"); w = c.groupby("j").apply(lambda g: pd.Series([g.bioguide_id[(g.k > k - 63) & (g.k <= k)].nunique() for k in g.k], g.index), include_groups=False); w = w.droplevel(0) if isinstance(w.index, pd.MultiIndex) else w; b = b.assign(nb=w)
    for q in (2, 3, 5): ln(b[b.nb >= q], f"buys, {q}+ members in 3 months")
