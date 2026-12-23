"""Ownership filings with direction: what a buy or sale by a director, a big holder or a broker (repo) says about the next 5-60 sessions."""
import re, sys, numpy as np, pandas as pd, panel
sys.path.insert(0, str(panel.R19)); import ix, lib
LN = re.compile(r"(Pembelian|Penjualan|Pelaksanaan[\w ]*|Hibah|Waris\w*|Lainnya|Pengalihan\w*|Konversi\w*|Dividen\w*)\s+(Ya|Tidak)\s+(Tidak Langsung|Langsung)\s+(.*?)\s*([\d.]+,\d\d)\s+(Saham\s+\w+|\S+\s+\S+)\s+([\d.]+,\d\d)\s+(\d{2}\W{0,4}\w{3}\W{0,4}\d{4})\s*(.*?)(?=(?:Pembelian|Penjualan|Pelaksanaan|Hibah|Waris|Lainnya|Pengalihan|Konversi|Dividen)[\w ]*\s+(?:Ya|Tidak)\s+(?:Tidak Langsung|Langsung)|Pemberi Kuasa|Saya bertanggung|$)")
n = lambda s: float(s.replace(".", "").replace(",", "."))
def lines(b): return [dict(kind=a[0].split()[0], repo=a[1] == "Ya", qty=n(a[4]), px=n(a[6]), why=a[8].strip()[:60]) for a in LN.findall(b)]
def table():
    x = pd.read_parquet(panel.D / "lk/parsed.parquet"); x["L"] = [lines(b) for b in x.body]; g = lambda k, f: [f([l for l in L if l["kind"] == k]) for L in x.L]
    x["buy"] = g("Pembelian", lambda q: sum(l["qty"] for l in q if not l["repo"])); x["sell"] = g("Penjualan", lambda q: sum(l["qty"] for l in q if not l["repo"])); x["bpx"] = g("Pembelian", lambda q: (sum(l["qty"]*l["px"] for l in q)/max(1e-9, sum(l["qty"] for l in q))) if q else np.nan)
    x["repo"] = [any(l["repo"] for l in L) or "repo" in b[:700].lower() for L, b in zip(x.L, x.body)]; x["dv"] = x.v1 - x.v0; x["dn"] = x.n1 - x.n0; x["ins"] = x.insider == "Ya"; x["broker"] = x.who.str.contains("SEKURITAS|SECURITIES", case=False, na=False); return x
if __name__ == "__main__":
    x = table(); m = panel.load(); print(len(x), x.t.min(), "no line", (x.L.str.len() == 0).mean().round(2), "repo", x.repo.mean().round(2), "ins", x.ins.mean().round(2), "broker", x.broker.mean().round(2)); c = m["close"].ffill(); i = c.index.searchsorted(x.t.dt.normalize()) - 1; x["cl"] = [c.iat[k, c.columns.get_loc(a)] if a in c.columns else np.nan for k, a in zip(i, x.code)]; x["amt"] = x.dn.abs() * x.cl; ks = (5, 20, 60)
    A = {"insider buy": x.ins & ~x.broker & (x.dn > 0) & ~x.repo, "insider buy >1bn": x.ins & ~x.broker & (x.dn > 0) & ~x.repo & (x.amt > 1e9), "insider sell": x.ins & ~x.broker & (x.dn < 0) & ~x.repo, "holder buy": ~x.ins & ~x.broker & (x.dn > 0) & ~x.repo, "holder buy >5bn": ~x.ins & ~x.broker & (x.dn > 0) & ~x.repo & (x.amt > 5e9), "holder sell": ~x.ins & ~x.broker & (x.dn < 0) & ~x.repo, "broker up": x.broker & (x.dn > 0), "broker down": x.broker & (x.dn < 0), "repo out (sell)": x.repo & ~x.broker & (x.dn < 0), "repo back (buy)": x.repo & ~x.broker & (x.dn > 0), "buy above market": (x.dn > 0) & (x.bpx / x.cl > 1.05), "buy under market": (x.dn > 0) & (x.bpx / x.cl < .9)}
    for k, q in A.items():
        e = x[q].sort_values("t"); d = e.groupby("code").t.diff(); e = e[d.isna() | (d > pd.Timedelta(days=20))]
        if len(e) < 5: print(k, len(e)); continue
        s = ix.study(m, e[["code", "t"]], ks=ks, minval=1e9); ix.show(k, s, ks=ks); lib.log("event", "LK " + k, "first in 20 days", "see lk_ev")
