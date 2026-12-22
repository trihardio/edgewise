"""Every IDX disclosure title class as an event: buy the next open after publication. Classes by normalised title and by keyword; both halves shown."""
import glob, re, sys
import pandas as pd, numpy as np, ix
x = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(ix.H / "data/idx_ann/*.parquet")))]).drop_duplicates("Id2")
x["t"] = pd.to_datetime(x.TglPengumuman); x["code"] = x.code.str.strip().str[:4]; x["T"] = x.JudulPengumuman.str.lower().str.replace(r"\s+", " ", regex=True).str.strip()
x = x[(x.JenisPengumuman == "STOCK") | True][["t", "code", "T"]]; x = x[~x["T"].str.contains("structured warrant|registrasi pemegang efek|nilai aktiva bersih|unit penyertaan|etf|liquidity provider")]
KW = {"split": "stock split|pemecahan (nilai nominal )?saham|pemecahan nilai", "takeover": "pengambilalihan|perubahan pengendali|akuisisi", "nego": "negosiasi", "tender": "tender", "rights_plan": "hmetd|rights issue|penambahan modal", "buyback": "pembelian kembali|buyback|buy back",
 "bonus": "saham bonus|dividen saham", "div_interim": "dividen (tunai )?interim|dividen interim", "dividend": "dividen", "merger": "penggabungan|merger", "contract": "kontrak|perjanjian|kerja ?sama", "new_control": "pemegang saham pengendali|pengendali", "going_private": "go private|perusahaan tertutup|delisting", "volatility": "volatilitas transaksi",
 "media": "pemberitaan media", "rups_lb_plan": "^pemberitahuan rencana rapat umum pemegang saham luar biasa", "rups_plan": "^pemberitahuan rencana rapat umum", "affil": "transaksi afiliasi", "material": "transaksi material", "litigation": "gugatan|perkara|pkpu|pailit", "default": "gagal bayar|penundaan pembayaran", "ownership": "kepemilikan", "mgmt": "perubahan (pengurus|anggota direksi|direksi)|pengunduran", "waran": "pelaksanaan waran|waran seri", "expose_incid": "public expose - insidentil|public expose insidentil", "nohmetd": "tanpa hmetd|tanpa hak memesan", "shareholder_change": "perubahan struktur pemegang saham", "loan": "fasilitas kredit|pinjaman", "name": "perubahan nama", "business": "kegiatan usaha", "corr_fs": "laporan keuangan .*koreksi", "fs": "^penyampaian laporan keuangan interim yang tidak diaudit$", "fs_year": "^penyampaian laporan keuangan tahunan$", "auditor": "akuntan publik", "exploration": "eksplorasi", "prospectus": "prospektus", "bond_rating": "pemeringkatan", "asset_sale": "penjualan aset|divestasi", "inquiry": "permintaan penjelasan bursa"}
if __name__ == "__main__":
    m = ix.load(); ks = (1, 5, 10, 20, 60); res = []
    def go(name, q):
        q = q.sort_values("t"); d = q.groupby("code").t.diff(); q = q[d.isna() | (d > pd.Timedelta(days=30))]     # first of a cluster
        s = ix.study(m, q, ks=ks, minval=1e9); s = s[s.fill] if len(s) else s
        if len(s) < 25: return
        r = dict(name=name[:40], n=len(s), days=s.d.nunique()); half = s.d < pd.Timestamp("2025-04-01")
        for k in ks:
            e = (s[f"r{k}"] - s[f"m{k}"]).clip(-1, 3); g = e.groupby(s.d).mean().dropna(); r[f"r{k}"] = s[f"r{k}"].mean() * 100; r[f"x{k}"] = e.mean() * 100; r[f"t{k}"] = g.mean() / g.std() * len(g) ** .5; r[f"a{k}"] = e[half].mean() * 100; r[f"b{k}"] = e[~half].mean() * 100
        res.append(r)
    for k, p in KW.items(): go("#" + k, x[x["T"].str.contains(p)])
    x["N"] = x["T"].str.replace(r"[\d/]+", "#", regex=True); v = x["N"].value_counts()
    for n in v[v >= 60].index: go(n, x[x["N"] == n])
    go("#ALL any title", x.sample(8000, random_state=1))
    r = pd.DataFrame(res); r.to_csv(ix.H / "out/ann_map.csv", index=False)
    c = ["name", "n", "days"] + [f"{a}{k}" for k in (5, 20, 60) for a in "xtab"]
    r[c].round(1).to_csv(ix.H / "out/ann_map_short.csv", index=False)
