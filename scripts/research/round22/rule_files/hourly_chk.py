"""Why are my hourly trades better than round 16's? The same files, the same bars, trade by trade; then the engine itself on some stocks."""
import pickle

from hourly import STEMS, w1
from base import *  # noqa: F403
from lemma.backtest import engine

m = panel(); patch(m); days = m["C"].index; cols = list(m["C"].columns)
for w in ("replay", "design"):
    a = pd.read_parquet(RES / f"round16/w3_idx/out/a_hourly_{w}.parquet"); a = a[(a.kind == "F") & (a.k == 1)]; b = pickle.load(open(DATA / f"hourly_{w}.pkl", "rb")); b = b[(b.ex == 0) & (b.cost == 1.)]
    if w == "replay": print(list(a.columns))
    for i, st in enumerate(STEMS):
        x, y = a[a.strat == st], b[b.si == i]
        if not len(x) or not len(y): print(w, st, len(x), len(y)); continue
        kx = set(zip(x.sym.astype(str).str[-4:], pd.to_datetime(x.entry_time).dt.tz_convert("Asia/Jakarta").dt.tz_localize(None).dt.normalize())); ky = [(cols[j][4:], days[t]) for j, t in zip(y.j, y.tin)]; inn = np.array([k in kx for k in ky])
        print(w, st[13:].ljust(26), "round 16", len(x), round(x.r.mean(), 2), "median", round(x.r.median(), 2), "| mine", len(y), round(y.R.mean(), 2), "median", round(y.R.median(), 2), "| of mine in round 16", int(inn.sum()), round(y.R[inn].mean(), 2), "not there", round(y.R[~inn].mean(), 2), "| my best 5", y.R.nlargest(5).round(1).tolist(), flush=True)
top = b[b.si == 3].nlargest(6, "R"); print(top.assign(sym=[cols[j] for j in top.j], d=days[top.tin], x=days[top.tout])[["sym", "d", "x", "ret", "dist", "R"]].to_string())
tot = bad = 0
for code in [cols[j][4:] for j in b[b.si == 3].j.value_counts().index[:12]]:
    df = w1.bars("design", code); df = df[~df.index.duplicated()]; df.attrs["symbol"] = f"IDX:{code}"
    for st in (STEMS[2], STEMS[3], STEMS[5]):
        sp = spec_of(st); r = engine.run(sp, df, f"IDX:{code}", costs=Costs(.15, .25, 0., 0.)).trades; s = build_signals(sp, df); o, h, l, c = (df[x].to_numpy(float) for x in ("open", "high", "low", "close")); lu, ld = _locks(f"IDX:{code}", o, h, l, c); man = manage_of(sp); ta = None
        if man["trail"]:
            from lemma.ta.indicators import atr
            ta = atr(df, man["trail"][0]).to_numpy()
        v = walk(o, h, l, c, np.flatnonzero(s["long_entry"].to_numpy(bool)).tolist(), s["stop_dist"].to_numpy(float), np.asarray(s["exit_long"], bool), lu, ld, np.zeros(len(c)), tick(h), man, ta); tot += len(r); n = min(len(r), len(v))
        bad += abs(len(r) - len(v)) + (int((np.abs((r.pnl / (r.entry * r.qty * 1.0015)).to_numpy()[:n] - np.array([q[5] for q in v[:n]])) > 1e-6).sum()) if n else 0)
print("engine against walker on hourly bars:", tot, "trades,", bad, "different")
