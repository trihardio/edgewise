"""First in line: always, in months when a member stood under 0.10% twice, and in the other months. Excess over QQQ, buy at the next open after the month-end, sell at the open after the notice (second Friday window) or at month-end."""
from data import *
f = pd.read_parquet(D / "line_picks.parquet"); g = np.load(D / "line_legs.npz"); N, X = g["N"].astype("f8"), g["D"].astype("f8"); L = N.shape[1]; on, idr = etf_oc("QQQ"); on, idr = np.nan_to_num(on), np.nan_to_num(idr)
low = pd.read_parquet(D / "low.parquet"); BAD = {("WBD", ""), ("CRWD", ""), ("ORLY", ""), ("NWSA", ""), ("SMCI", "")}; low = low[~low.t.isin([b[0] for b in BAD]) & ~((low.t == "FTNT") | low.t.isin(["CERN", "LLTC", "SPLS"]))]; flag = set(low.s[low.w2 < 10])
def tstat(x): x = np.asarray(x); x = x[np.isfinite(x)]; return f"{100*x.mean():+.2f}% t{x.mean()/x.std(ddof=1)*len(x)**.5:.1f} up{100*(x>0).mean():.0f}% n{len(x)}" if len(x) > 2 else str(np.round(x, 3))
def ex(i, h0, h1, first="open"):
    """excess over QQQ from the open (or close) of the pick day to the open of session h1 after it"""
    s = f.s[i]; a = np.r_[N[i][:h1 + 1]]; b = X[i][:h1]; qa = on[s + 1:s + 2 + h1]; qb = idr[s + 1:s + 1 + h1]; a, qa = a.copy(), qa.copy(); k = min(len(a), len(qa)); a, qa = a[:k], qa[:k]
    if first == "open": a[0] = 0; qa[0] = 0
    return np.prod(1 + a) * np.prod(1 + b[:k - 1]) - np.prod(1 + qa) * np.prod(1 + qb[:k - 1])
def secfri(s):
    """sessions from the month-end s to the day a notice is due: the sixth session before the Monday (or next open day) after the third Friday (rule book)"""
    m = days[s].astype("datetime64[M]") + 1; d = np.arange(m.astype("datetime64[D]"), (m + 1).astype("datetime64[D]")); w = [x for x in d if pd.Timestamp(x).dayofweek == 4][2]; return ix(w, "right") - 6 - s
_ev = events(); _ev = _ev[(_ev.side == "add") & (_ev.a > 25)]
def public(s, h, t):
    """was t already named when the trade is placed (close of session s+h)?"""
    return bool(((_ev.t == t) & (_ev.a <= s + h) & (_ev.e > s - 30)).any())
if __name__ == "__main__":
    f["h"] = [secfri(s) for s in f.s]; keep = [not public(s, h, t) for s, h, t in zip(f.s, f.h, f.t)]; f = f[keep].copy(); f["rank"] = f.groupby("s").cumcount() + 1; f["night"] = [N[i][h] - (on[s + 1 + h] if s + 1 + h < T else 0) if h < L else np.nan for i, (s, h) in zip(f.index, zip(f.s, f.h))]; f["flag"] = f.s.isin(flag); f["y"] = f.d.str[:4].astype(int); f.loc[f.d.str[5:7] == "12", "y"] += 1; f["mo"] = f.d.str[5:7].astype(int); f["tof"] = [ex(i, 0, h) if s + 1 + h < T else np.nan for i, (s, h) in zip(f.index, zip(f.s, f.h))]; f["mon"] = [ex(i, 0, 20) if s + 21 < T else np.nan for i, s in zip(f.index, f.s)]; f.to_parquet(D / "ev1.parquet")
    for nme, w in (("all months", f.y > 0), ("flagged", f.flag), ("not flagged", ~f.flag), ("before December change", f.mo == 11), ("2015-20", f.y < 2021), ("2021-26", f.y >= 2021)):
        print(nme)
        for k in (1, 3, 5): x = f[w & (f["rank"] <= k)].groupby("s")[["tof", "night", "mon"]].mean(); print("  first", k, "| to the open after Friday's notice", tstat(x.tof), "| that night", tstat(x.night), "| 20 sessions", tstat(x.mon))
    x = f[f.flag & (f["rank"] <= 1)]; print(" ".join(f"{r.d[2:7]}:{r.t}{100*r.tof:+.0f}({100*r.night:+.1f})" for r in x.itertuples()))
