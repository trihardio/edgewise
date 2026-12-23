"""Resumable SEC downloads: rights-offering prospectuses, closed-end fund own tenders, then the odd-lot results documents. Everything saved in parts. args: rights | cef | odd"""
import sys, pandas as pd
from oddlot_dl import hits, doc, D
def save(x, f): x.to_parquet(f.with_suffix(".tmp")); f.with_suffix(".tmp").rename(f)
def part(tag, q, fm, a, b):
    f = D / f"fts_{tag}_{fm.replace('/', '').replace(' ', '')}_{a[:4]}.parquet"
    if not f.exists(): x = hits(q, fm, a, b); save(x.assign(q=fm), f); print(tag, fm, a, len(x), flush=True)
    return pd.read_parquet(f)
if __name__ == "__main__":
    for w in sys.argv[1:]:
        if w == "rights":
            q = '"rights offering" "subscription price"'; T3 = (("2004-01-01", "2012-12-31"), ("2013-01-01", "2019-12-31"), ("2020-01-01", "2026-12-22"))
            L = [part("rights", q, fm, a, b) for fm in ("497", "424B3") for a, b in T3] + [part("rights", q, "424B2", *T3[0]), part("rights", q, "424B2", *T3[1])] + [part("rightscef", q + ' "closed-end"', fm, a, b) for fm, a, b in (("424B2", *T3[2]), ("424B5", *T3[1]), ("424B5", *T3[2]))]     # bank notes flood 424B2 after 2020, so the fund word is added there
            save(pd.concat(L), D / "rights_hits.parquet")
        if w == "cef":
            L = [part("ceft", '"net asset value" "stock exchange" "closed-end"', fm, f"{y}-01-01", f"{y + 1}-12-31") for fm in ("SC TO-I", "SC TO-I/A") for y in range(2004, 2027, 2)]; save(pd.concat(L), D / "ceft_hits.parquet")
        if w == "odd":
            x = pd.read_parquet(D / "odd_hits.parquet"); x["fd"] = pd.to_datetime(x.fd); o = x[(x.k == "odd") & (x.form == "SC TO-I")].drop_duplicates("an").sort_values("fd"); fin = x[x.k == "fin"]; f = D / "odd_docs.parquet"; old = pd.read_parquet(f).to_dict("records") if f.exists() else []; done = {r["an"] for r in old}; print("offers", len(o), "done", len(done), flush=True)
            for q in o.itertuples():
                if q.an in done: continue
                g = fin[(fin.cik == q.cik) & (fin.fd > q.fd + pd.Timedelta(days=18)) & (fin.fd < q.fd + pd.Timedelta(days=130))].copy(); r = dict(cik=q.cik, name=q.name, d0=q.fd, an=q.an, file=q.file, dfin=None, txt=None)
                if len(g): g["e"] = ~g.ft.fillna("").str.startswith("EX-99"); z = g.sort_values(["fd", "e"], ascending=[False, True]).iloc[0]; r |= dict(dfin=z.fd, txt=doc(f"/Archives/edgar/data/{int(z.cik)}/{z.an.replace('-', '')}/{z.file}")[:6000])
                old.append(r)
                if len(old) % 25 == 0: save(pd.DataFrame(old), f); print(len(old), flush=True)
            save(pd.DataFrame(old), f); print("odd done", len(old), flush=True)
