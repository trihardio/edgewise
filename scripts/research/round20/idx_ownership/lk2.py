"""Ownership filings in the older layout (2023-07 to 2025-11): who (director, commissioner, controller, holder above 5%), each trade line, purpose. Joined with the e-form table of lk_ev.py, then the same event study over three years."""
import re, sys, numpy as np, pandas as pd, panel, lk_get, lk_parse, lk_ev
D = lk_get.D; MON = "Januari|Februari|Maret|April|Mei|Juni|Juli|Agustus|September|Oktober|November|Desember"; n = lambda s: float(s.replace(".", "").replace(",", "."))
LN = re.compile(rf"(Pembelian|Penjualan|Lainnya|Hibah|Waris|Pengalihan|Repo|Konversi|Pelaksanaan[^\d]*)\s*([\d.,]+)\s+\d{{1,2}} (?:{MON}) \d{{4}} ([\d.]+(?:,\d+)?)")
def parse(t):
    t = t.split("Letter / Announcement No.")[0]; k = re.search(r"Kategori (.*?)Status Pengedali(.*?)Nama Saham", t, re.S); w = re.search(r"Tujuan Transaksi(.*?)Jumlah Saham Setelah", t, re.S); L = [(a.split()[0], n(p), n(q)) for a, p, q in LN.findall(t)]; s = lambda k_: sum(q for a, p, q in L if a == k_); v = lambda k_: sum(p * q for a, p, q in L if a == k_)
    return dict(cat=k.group(1).strip()[:60] if k else None, ctrl=bool(k) and "Bukan" not in k.group(2), why=w.group(1).strip()[:60] if w else None, lines=len(L), buy=s("Pembelian"), sell=s("Penjualan"), vb=v("Pembelian"), vs=v("Penjualan"), broker=bool(re.search("sekuritas|securities", t[:1500], re.I)))
if __name__ == "__main__":
    q = lk_get.table(); q = q[q.url.notna() & ~q.name.fillna("").str.startswith("LK-")].copy(); q["f"] = [D / "pdf" / u.split("?")[0].split("/")[-1].replace(".pdf-0", ".pdf") for u in q.url]; q = q[[f.exists() for f in q.f]]; c = D / "parsed_old.parquet"; o = pd.read_parquet(c) if c.exists() else pd.DataFrame(columns=["url"]); R = []
    for r in q[~q.url.isin(o.url)].itertuples():
        try: R.append(dict(t=r.t, code=r.code, url=r.url, val=r.val, **parse(lk_parse.text(r.f))))
        except Exception as e: R.append(dict(t=r.t, code=r.code, url=r.url, val=r.val, cat="err " + str(e)[:40], lines=0))
    x = pd.concat([o, pd.DataFrame(R)]) if len(o) else pd.DataFrame(R); x.to_parquet(c); print(len(x), x.t.min(), x.t.max(), "no lines", (x.lines == 0).mean().round(2)); print(x.cat.value_counts().head(8).to_dict()); print(x.why.fillna("").str.lower().str.replace("\n", " ").value_counts().head(12).to_dict())
