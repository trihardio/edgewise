"""Ownership filing PDFs -> one row a filing: who, director or not, votes before and after, and each trade line (buy or sell, shares, price, date, purpose)."""
import json, pathlib, re, sys
import pandas as pd, pypdfium2 as pdf, panel, lk_get
D = panel.D / "lk"; num = lambda s: float(s.replace(".", "").replace(",", "."))
def text(f):
    d = pdf.PdfDocument(str(f)); t = "\n".join(d[i].get_textpage().get_text_bounded() for i in range(len(d))); d.close(); return t.replace("\r", "")
def parse(t):
    g = lambda p, k=1: (lambda m: m.group(k).strip() if m else None)(re.search(p, t)); o = {}
    o["who"] = g(r"Nama \(sesuai SID\) : (.+)") or g(r"Nama[^\n:]*: *(.+)"); o["insider"] = g(r"Anggota Direksi/Dewan Komisaris : (.+)"); o["pos"] = g(r"\nJabatan : ?(.*)"); o["nat"] = g(r"Kewarganegaraan : (.+)")
    for k, p in dict(n0=r"Jumlah Saham Sebelum Transaksi : ([\d.,]+)", n1=r"Jumlah Saham Setelah Transaksi : ([\d.,]+)", v0=r"Hak Suara Sebelum Transaksi : ([\d.,]+)", v1=r"Hak Suara Setelah Transaksi : ([\d.,]+)").items():
        s = g(p); o[k] = num(s) if s else None
    b = t.split("REPORT OF OWNERSHIP")[0]; b = b[b.find("Tujuan"):] if "Tujuan" in b else b; o["types"] = "|".join(sorted(set(re.findall(r"\b(Pembelian|Penjualan|Hibah|Waris|Lainnya|Pengalihan|Pelaksanaan|Repo|Penjaminan|Konversi|Dividen)\b", b)))); o["body"] = " ".join(b.split())[:700]; o["old"] = "Hak Suara Setelah" not in t; return o
if __name__ == "__main__":
    q = lk_get.table(); q = q[q.url.notna()].copy(); q["f"] = [D / "pdf" / u.split("?")[0].split("/")[-1].replace(".pdf-0", ".pdf") for u in q.url]; c = D / "parsed.parquet"
    old = pd.read_parquet(c) if c.exists() else pd.DataFrame(columns=["url"]); R = []
    for r in q[pd.Series([f.exists() for f in q.f], q.index) & ~q.url.isin(old.url)].itertuples():
        try: o = parse(text(r.f))
        except Exception as e: o = dict(err=str(e)[:60])
        R.append(dict(t=r.t, code=r.code, url=r.url, val=r.val, name=r.name, **o))
    x = pd.concat([old, pd.DataFrame(R)]) if len(old) else pd.DataFrame(R); x.to_parquet(c); print(len(x), "parsed", x.t.min(), x.t.max(), "no votes", x.v1.isna().mean().round(3), "types", x.types.value_counts().head(8).to_dict())
