"""The Nasdaq-100 waiting line: Nasdaq companies outside the index, no financials, by market value. Exchange by date: today's Nasdaq list, four-letter tickers for the dead, moves from NYSE by hand (8-K item 3.01 plus about 8 sessions)."""
from data import *
import panel as p, duckdb
assert T <= p.T + 20; off = int(np.searchsorted(days, p.days[0])); pT = p.T      # days of data.py start at 2009-12-01
YS = p.z["YS"].astype(str); L4 = np.array([len(re_) >= 4 and re_.isalpha() for re_ in YS]); now = set(x.split("|")[0] for x in open(D / "nasdaqlisted.txt", encoding="utf-8")); other = set(x.split("|")[0] for x in open(D / "otherlisted.txt", encoding="utf-8"))
last = p.tk.sort_values("b").groupby("cik").t.last().reindex(p.ciks).fillna("").values.astype(str); NAS = np.array([(y in now) if (y in now or y in other) else len(t) >= 4 for y, t in zip(YS, last)])
MOVE = {k: v for k, v in (x.split(":") for x in """HON:2021-05-11 PEP:2017-12-20 EXC:2019-09-25 AEP:2020-10-01 KDP:2020-09-21 AZN:2020-09-25 LIN:2023-11-07 WMT:2025-12-09 KMB:2025-05-30 PLTR:2024-11-26 SHOP:2025-03-31 TRI:2025-02-25 ROP:2023-07-05 DASH:2023-09-27 PANW:2021-10-25
 BKR:2021-11-09 UAL:2018-09-07 CSX:2015-12-22 WDAY:2017-09-14 XEL:2018-01-02 LNT:2018-12-31 TMUS:2015-10-27 TXN:2012-01-03 MDLZ:2012-06-26 MAR:2013-10-21 HLT:2026-11-02 GM:2026-10-15 FISV:2025-11-11 FER:2024-05-09 CCEP:2021-06-01 COO:2023-09-25 LOGI:2001-01-01 EVRG:2022-12-28 DPZ:2024-12-24 LNG:2100-01-01""".split())}
NYSE = set("TWTR SNAP UBER PINS SPOT YUMC BABA MOBL SQ XYZ".split()); FROM = np.zeros(p.N, int)
for t, d in MOVE.items():
    for j in np.flatnonzero((YS == t) | (last == t)): FROM[j] = p.ix(d); NAS[j] = True
for j in range(p.N):
    if YS[j] in NYSE or last[j] in NYSE: NAS[j] = False
c = duckdb.connect(); sic = c.execute(f"select cik, any_value(sic) sic from '{p.U}/idx.parquet' where sic<>'' group by 1").df().set_index("cik").sic.reindex(p.ciks); sic = pd.to_numeric(sic, errors="coerce").fillna(0).values.astype(int); FIN = ((sic >= 6000) & (sic < 6500)) | ((sic >= 6700) & (sic < 6800))
m2 = np.load(D / "mc2.npz"); MJ, MB = m2["J"], m2["B"]; first = np.argmax(np.isfinite(np.asarray(p.P[:], "f4")), axis=0)
nj = z["j"]; mem = pd.Series({int(j): n for n, j in enumerate(nj) if j == j and j >= 0})      # panel column -> ndx column
mp = pd.read_parquet(R22 / "ndx_rotation/data/map.parquet"); mp["a"] = mp.a.astype(str).str[:10].replace({"None": "", "NaT": "", "nan": ""}); mp["b"] = mp.b.astype(str).str[:10].replace({"None": "9999", "NaT": "9999", "nan": "9999"}); AKA = {"META": "FB", "GOOG": "GOOGL", "BKNG": "PCLN", "FI": "FISV", "VTRS": "MYL", "LUMN": "CTL", "ON": "ONNN", "QVCGA": "LINTA"}
def ps(s): return min(int(np.searchsorted(p.days, days[s])), p.T - 1)
def value(s):
    s = ps(s); m = np.array(p.MC[s], "f8"); m[MJ] = np.where(np.isfinite(m[MJ]), m[MJ], MB[s]); m[~np.isfinite(np.asarray(p.P[s], "f8"))] = np.nan; return m
def line(s, k=8, at=None):
    """the first k outsiders at close s, by value on day `at` (default s): panel columns and values"""
    m = value(at if at is not None else s); q = ps(s); inside = np.zeros(p.N, bool)
    for j, n in mem.items():
        if M[s, n] or M[min(s + 1, T - 1), n] and False: inside[j] = True
    d = str(days[s]); names = set(mp.tk[(mp.a <= d) & (mp.b > d)]); names |= {x for x, y in AKA.items() if y in names} | {y for x, y in AKA.items() if x in names}; inside |= np.isin(YS, list(names)) | np.isin(last, list(names)); turn = np.asarray(p.DV20[q], "f8") * 252 / m
    ok = (turn > .25) & NAS & ~FIN & ~inside & (FROM <= q) & (q - first >= 63) & np.isfinite(m) & (p.LAST >= q); i = np.flatnonzero(ok); i = i[np.argsort(-m[i])][:k]; return i, m[i]
if __name__ == "__main__":
    v = events(); v = v[(v.side == "add") & (v.a > 25) & (v.eff >= "2011-06-01") & ~v.spin]; g = []
    for r in v.itertuples():
        s = r.a - 1; i, m = line(s, 400); j = nj[r.n] if r.n >= 0 else np.nan; w = np.flatnonzero(i == j) if j == j else []; g.append(int(w[0]) + 1 if len(w) else 999)
    v["rank"] = g; v["night"] = [ON[r.a, r.n] if r.n >= 0 else np.nan for r in v.itertuples()]; print("rank of the named in my line:", v.groupby("kind")["rank"].describe(percentiles=[.25, .5, .75]).round(0).to_string())
    for (e, a, k), h in v.groupby(["eff", "ann", "kind"]):
        i, m = line(int(h.a.iloc[0]) - 1, 11); print(a, k, "|", " ".join(f"{r.t}#{r.rank}" for r in h.itertuples()), "| line:", " ".join(f"{YS[j] or last[j]}{x/1e9:.0f}" for j, x in zip(i, m)))
