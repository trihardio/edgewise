"""El Nino to crops and gas. Weekly Nino 3.4 anomaly (CPC, out the Monday after). Signs fixed from the crop literature before looking: El Nino lifts palm and soy oil, sugar, cocoa, robusta, wheat; lowers corn, soybeans, soymeal, natural gas, arabica."""
import re, numpy as np, pandas as pd, base as B, net
L = [l for l in open(net.RAW / "wksst.txt") if re.match(r"\s*\d\d[A-Z]{3}\d{4}", l)]; o = {}
for l in L: v = re.findall(r"-?\d+\.\d", l); o[pd.to_datetime(l.split()[0], format="%d%b%Y")] = float(v[5])
n = pd.Series(o).sort_index(); print(len(n), n.index[0].date(), n.index[-1].date(), n.tail(3).to_dict(), n.groupby(n.index.year).mean().round(1).tail(12).to_dict())
SG = dict(SOYOIL=1, SUGAR11=1, COCOA=1, ROBUSTA=1, WHEAT=1, CORN=-1, SOYBEAN=-1, SOYMEAL=-1, GAS_US=-1, COFFEE=-1); MK = list(SG); b = B.book(MK, "1993"); days = b.z.index; rows = []
def known(s): x = s.copy(); x.index = x.index + pd.Timedelta(days=5); return x.reindex(days.union(x.index)).ffill(limit=8).reindex(days)
for k, s in {"level": n, **{f"change {w}w": n.diff(w) for w in (4, 13, 26)}, "level then change 13w": n.rolling(4).mean() + 2 * n.diff(13)}.items():
    z = known(s); z = (z / z.abs().expanding(500).mean()).clip(-2, 2); f = pd.DataFrame({m: z * SG[m] for m in MK}).where(b.live); Y = B.single(b, f); y = Y.mean(axis=1)["1995":]; B.log("enso", k, y); rows.append((k, B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), *[round(B.sr(Y[m]["1995":]), 2) for m in MK]))
print(pd.DataFrame(rows, columns=["signal", "all", "95-09", "10-17", "18-26"] + [m[:6] for m in MK]).round(2).to_string(index=False))
