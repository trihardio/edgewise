"""Which insider purchases are followed by drift? Return over IWM from the close after publication; one event an issuer per 21 sessions; t by calendar month."""
from lib import *
import sys
e = pd.read_parquet(D / "ev.parquet"); RT = terminal(R); L = np.zeros((T + 1, N), "f4", order="F"); np.cumsum(np.log1p(np.clip(RT, -.999, 5)), 0, out=L[1:]); del RT; I = np.r_[0, np.cumsum(np.log1p(etf("IWM")))]
for h in (5, 21, 63, 126, 252):
    x = np.minimum(e.k + h, T - 1); ok = e.k + h < T; e[f"r{h}"] = np.where(ok, np.exp(L[x + 1, e.j] - L[e.k + 1, e.j]) - np.exp(I[x + 1] - I[e.k + 1]), np.nan)
e["y"] = yr[e.k]; e["mo"] = pd.to_datetime(e.kd).dt.strftime("%Y%m"); e = e[(e.p >= 2) & (e.trd60 > .3)]
e.to_parquet(D / "ev1.parquet")
def row(nm, m, hs=(5, 21, 63, 126)):
    x = e[m].sort_values("k"); g = x.groupby("j").k.diff(); x = x[~(g < 21)]; out = [nm, len(x)]
    for h in hs:
        r = x[f"r{h}"].clip(-1, 3); mm = r.groupby(x.mo).mean().dropna(); out += [round(100 * r.mean(), 2), round(100 * r.median(), 2), round(mm.mean() / mm.std() * len(mm) ** .5 / (max(1, h / 21) ** .5), 1)]
    return out
A = pd.Series(True, e.index); rows = [row("all", A)]
for nm, m in {"val<10k": e.val30 < 1e4, "10-50k": e.val30.between(1e4, 5e4), "50-250k": e.val30.between(5e4, 25e4), "250k-1m": e.val30.between(25e4, 1e6), ">1m": e.val30 > 1e6,
  "nod>=2": e.nod >= 2, "nod>=3": e.nod >= 3, "nod>=5": e.nod >= 5, "off>=2": e.noff >= 2, "ceo/cfo": e.role.fillna("").str.contains("CEO|CFO"), "ten only": e.ten & ~e.off & ~e.dir, "routine": e.routine, "not routine": ~e.routine,
  "mc<100m": e.mc < 1e8, "100-300m": e.mc.between(1e8, 3e8), "300m-1b": e.mc.between(3e8, 1e9), "1-5b": e.mc.between(1e9, 5e9), ">5b": e.mc > 5e9,
  "m126<-30%": e.m126 < -.3, "-30..0": e.m126.between(-.3, 0), "0..30": e.m126.between(0, .3), ">30%": e.m126 > .3, "hc>50%": e.hc > .5, "hc 10-50": e.hc.between(.1, .5), "hc<2%": e.hc < .02,
  "nod3 & 250k": (e.nod >= 3) & (e.val30 > 25e4), "nod3 250k mc<1b": (e.nod >= 3) & (e.val30 > 25e4) & (e.mc < 1e9), "nod3 250k m126<-20": (e.nod >= 3) & (e.val30 > 25e4) & (e.m126 < -.2), "nod3 250k m126>0": (e.nod >= 3) & (e.val30 > 25e4) & (e.m126 > 0),
  "ceo 250k": e.role.fillna("").str.contains("CEO|CFO") & (e.val > 25e4), "ceo 250k mc<2b": e.role.fillna("").str.contains("CEO|CFO") & (e.val > 25e4) & (e.mc < 2e9)}.items(): rows.append(row(nm, m))
print(pd.DataFrame(rows, columns="grp n m5 md5 t5 m21 md21 t21 m63 md63 t63 m126 md126 t126".split()).to_string(index=False))
