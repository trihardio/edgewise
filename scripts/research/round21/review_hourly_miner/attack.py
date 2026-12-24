"""Attacks on the lab's targets with the reviewer's account: yearly restart (the lab's own), past-only bag scale, start state, exposure, coins, sides, delay, slippage, set choice."""
from replay import *
from replay import _mm
def out(n, d): s = stats(d); print(f"{n:52} {s['cagr']:6.1f}% Sh {s['sh']:5.2f} fall {s['dd']:5.1f} |", " ".join(f"{k%100}:{v:+.0f}" for k, v in s["yrs"].items()), flush=True); return s
H = lambda t: int(np.searchsorted(ix, pd.Timestamp(t, tz="UTC")))
CH = {2022: (.015, 0), 2023: (.015, 0), 2024: (.015, 0), 2025: (.015, 0), 2026: (.006, 1)}
def chainacct(z, start="01-01", prev=0, **k):   # flat at each year's start (start of the year, or `prev` days before it)
    return pd.concat([account(z, *CH[y], h0=H(f"{y}-01-01") - 24 * prev, **k)[str(y)] for y in CH])
if __name__ == "__main__":
    z = np.load(D / "lab_six_0.2.npy"); lab = pd.read_csv(ME.parent / "hourly_miner/returns_six.csv", index_col=0, parse_dates=True).ret; lab.index = lab.index.tz_localize("UTC"); out("lab file", lab)
    d = chainacct(z); out("lab targets, my account, flat each 1 January", d); j = pd.concat([d, lab], axis=1).dropna(); print("   corr", round(j.corr().iloc[0, 1], 4), "gap bp/day", round((j.iloc[:, 0] - j.iloc[:, 1]).abs().mean() * 1e4, 2))
    v = [out(f"  started flat {p} days earlier", chainacct(z, prev=p)) for p in (7, 14, 21, 30, 45, 60, 90)]; print("   start-state mean cagr", round(np.mean([s["cagr"] for s in v]), 1), "Sharpe", round(np.mean([s["sh"] for s in v]), 2))
    x = sum(norm(labsum([b], 0)[0]) for b in SIX) / 6; zp = norm(x); np.save(D / "lab_six_past.npy", zp); dp = chainacct(zp); out("each set scaled by its past only", dp)
    v = [out(f"  past scale, flat {p} days earlier", chainacct(zp, prev=p)) for p in (7, 14, 21, 30, 45, 60, 90)]; print("   mean cagr", round(np.mean([s["cagr"] for s in v]), 1), "Sharpe", round(np.mean([s["sh"] for s in v]), 2), "2022", round(np.mean([s["yrs"][2022] for s in v]), 1))
    ch = {}
    for y in CH: b, e = CH[y]; ch[y] = account(zp, b, e, h0=H(f"{y}-01-01"), pnl=True)
    for y, (q, tu, gr, pc) in ch.items():
        i = slice(H(f"{y}-01-01") // 24, H(f"{y+1}-01-01") // 24 if y < 2026 else T // 24); p = pc[i].sum(0); o = np.argsort(-p); print(y, "held gross", gr[i].mean().round(2), "turnover/day", tu[i].mean().round(3), "best coins", [(str(syms[k]), round(100 * float(p[k]), 1)) for k in o[:4]], "worst", [(str(syms[k]), round(100 * float(p[k]), 1)) for k in o[-2:]], "sum", round(100 * float(p.sum()), 1), "top5", round(100 * float(p[o[:5]].sum()), 1), "coins>0", int((p > 0).sum()), "of", int((p != 0).sum()))
    for n, kw in (("2x cost", dict(mult=2.)), ("no cost", dict(mult=0.)), ("1 h late", dict(lag=1)), ("2 h late", dict(lag=2)), ("4 h late", dict(lag=4)), ("12 h late", dict(lag=12)), ("alts 25 bp a side", dict(cost=np.where(cst < .001, cst, .0025).astype(np.float32)))): out("past scale, " + n, chainacct(zp, **kw))
    out("longs only leg", chainacct(np.maximum(zp, 0))); out("shorts only leg", chainacct(np.minimum(zp, 0)))
    mk = pd.Series(np.load(D / "mk.npy"), ix).resample("D").sum(); bt = pd.Series(_mm["R"][pos["BTCUSDT"]].astype(float), ix).resample("D").sum(); J = pd.concat([dp, mk, bt], axis=1, keys=["x", "m", "b"]).dropna(); A = np.c_[np.ones(len(J)), J.m, J.b]; be, *_ = np.linalg.lstsq(A, J.x, rcond=None); e = J.x - A @ be; se = np.sqrt(e.var() * np.linalg.inv(A.T @ A)[0, 0]); print("against average coin and BTC: betas", be[1:].round(3), "left a year", round(be[0] * 36500, 1), "t", round(be[0] / se, 2))
    e8 = sum(norm(labsum([b], 0)[0]) for b in SIX + ["m_neu_4_0_0", "m_new_3_0_0"]) / 8; out("eight sets, past scale, same settings", chainacct(norm(e8)))
    dp.rename("ret").rename_axis("date").to_csv(D / "past_scale.csv")
