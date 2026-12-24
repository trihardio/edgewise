"""Three smaller questions: what each chart check is worth, what the hourly picks earned in round 16's replay, and the journal's 135 IDX lines bought at the next open with costs instead of at the signal's close without."""
from grades import *
import pyarrow.parquet as pq
u = p[p.liq].dropna(subset=["f20"]); mo = u.date.dt.to_period("M")
for b, n in enumerate(("trend", "structure", "volume", "level", "relative strength", "volatility")):
    on = pd.Series((u["flags"].to_numpy(int) >> b & 1) == 1, u.index); d = (u[on].groupby(mo[on]).f20.mean() - u[~on].groupby(mo[~on]).f20.mean()).dropna(); print(f"{n:18} on {100 * on.mean():.0f}% | mean on {100 * u[on].f20.mean():+.2f}% off {100 * u[~on].f20.mean():+.2f}% | up on {100 * (u[on].f20 > 0).mean():.0f}% off {100 * (u[~on].f20 > 0).mean():.0f}% | monthly difference {100 * d.mean():+.2f} t {d.mean() / d.std() * len(d) ** .5:.1f}")
W = RES / "round16/w3_idx/out"
for f in ("a_hourly_replay", "a_hourly_design"):
    c = [x for x in ("strat", "kind", "r", "pct", "sig_day") if x in pq.ParquetFile(W / f"{f}.parquet").schema.names]; h = pd.read_parquet(W / f"{f}.parquet", columns=c); g = h.groupby("kind").agg(n=("r", "size"), won=("r", lambda x: 100 * (x > 0).mean()), R=("r", "mean")); print(f, h.sig_day.min(), h.sig_day.max()); print(g.round(2).to_string()); print(h.groupby(["strat", "kind"]).r.mean().unstack().round(2).to_string())
from live import P, o, tk
import json
from lemma.screener import learn
j = [json.loads(q) for q in open(ROOT / "data/screener/journal.jsonl")]; j = [e for e in j if e["market"] == "idx" and e.get("plan")]; days = P["close"].index; R0, R1 = [], []
def load(sym, tf, start): t = sym[4:]; a = pd.DataFrame({k: (P[k][t] if k != "open" else o[t]) for k in ("open", "high", "low", "close", "volume")}).dropna(); a.index = a.index.tz_localize("UTC"); return a
for e in j: e["outcome"] = None
learn.resolve(j, loader=load)
for e in j:
    if not e["outcome"]: continue
    t = e["symbol"][4:]; d = pd.Timestamp(e["signal_t"], unit="s").normalize(); i = days.searchsorted(d, "right"); a = o[t].iloc[i]
    if not np.isfinite(a) or a <= e["plan"]["stop"]: continue
    x = e["outcome"]["exit"]; k = float(tk[t].iloc[i]); R0.append(e["outcome"]["r"]); R1.append(((x - k) * .9975 - (a + k) * 1.0015) / e["plan"]["risk_per_unit"])
print("journal, as the app counts it:", round(np.mean(R0), 3), "R, won", round(np.mean(np.array(R0) > 0), 2), "| bought at the next open, with costs:", round(np.mean(R1), 3), "R, won", round(np.mean(np.array(R1) > 0), 2), "lines", len(R1))
