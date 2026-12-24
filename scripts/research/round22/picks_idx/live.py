"""What he really saw: every IDX pick in data/briefs (20 November to 23 December 2026) and every IDX line of the Screener journal, scored from the exchange's own daily summary.
Buy at the next open, sell 1 (intraday picks: the same day's close), 5 or 10 sessions later, or by the pick's own stop and target. Fees, one tick a side. Beside it: the average liquid stock of the same day."""
import json, collections
from base import *
from lemma.screener import learn
from out import lt
c = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value"]
x = pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=c)
x["date"] = pd.to_datetime(x.date); x = x[x.date >= "2026-08-01"]; P = {q: x.pivot(index="date", columns="code", values=q).astype("float64") for q in c[2:]}; days = P["close"].index
cl = P["close"].where(P["close"] > 0); fac = (P["prev"] / cl.ffill().shift(1)).where(lambda z: (z - 1).abs() > 1e-4, 1.).fillna(1.); adj = fac[::-1].cumprod()[::-1].shift(-1).fillna(1.)          # later corporate actions
o = P["open"].where(P["open"] > 0).fillna(P["prev"].clip(P["low"], P["high"])).where(P["volume"] > 0); tk = pd.DataFrame(lt(o.fillna(1.).to_numpy()), o.index, o.columns)
buy = (o + tk) * 1.0015 * adj; sell = (o - tk) * .9975 * adj; ce = (cl - pd.DataFrame(lt(cl.fillna(1.).to_numpy()), cl.index, cl.columns)) * .9975 * adj; lock = (P["high"] == P["low"]) & (cl / P["prev"] - 1 >= .065); buy = buy.mask(lock | (o / P["prev"] - 1 >= .197))
liq = (P["value"].fillna(0).rolling(20).median() >= 1e9) & (cl >= 60); s2 = sell.bfill()
def fwd(h): return s2.shift(-1 - h) / buy.shift(-1) - 1 if h else ce.shift(-1) / buy.shift(-1) - 1
F = {h: fwd(h) for h in (0, 5, 10)}; base = {h: F[h].where(liq).mean(axis=1) for h in F}
rows = []
for f in sorted((ROOT / "data/briefs").glob("2026-*.json")):
    d = json.loads(f.read_text()); p = d.get("picks") or {}; day = pd.Timestamp(f.stem)
    for k in ("intraday", "swing", "bagger"):
        for n, q in enumerate(p.get(k) or []):
            s = q.get("strategy") or {}; t = q["ticker"]; pl = q["plan"]; r = dict(day=day, kind=k, n=n, t=t, fired=q.get("fired"), grade=q.get("trade_grade"), strat=str(s.get("spec")).split("/")[-1][:-5], risk=q.get("risk"), dist=(pl["entry"] - pl["stop"]) / pl["entry"] if pl.get("stop") else np.nan)
            for h in F: r[f"f{h}"] = F[h].at[day, t] if day in F[h].index and t in F[h] else np.nan; r[f"b{h}"] = base[h].get(day, np.nan)
            r["liq"] = bool(liq.at[day, t]) if day in liq.index and t in liq else False; rows.append(r)
r = pd.DataFrame(rows); r.to_parquet(D / "live_picks.parquet"); pd.set_option("display.width", 200)
def show(g, q, h):
    z = q.dropna(subset=[f"f{h}"]); d = z.groupby("day")[[f"f{h}", f"b{h}"]].mean()
    return dict(group=g, sessions=h or "same day", picks=len(z), days=len(d), up=f"{100 * (z[f'f{h}'] > 0).mean():.0f}%", mean=f"{100 * z[f'f{h}'].mean():.1f}%", median=f"{100 * z[f'f{h}'].median():.1f}%", win=f"{100 * z[f'f{h}'][z[f'f{h}'] > 0].mean():.1f}%", loss=f"{100 * z[f'f{h}'][z[f'f{h}'] <= 0].mean():.1f}%", random=f"{100 * z[f'b{h}'].mean():.1f}%", in_R=f"{(z[f'f{h}'] / z.dist).mean():.2f}")
T = [show("intraday", r[r.kind == "intraday"], 0)] + [show("intraday " + g, r[(r.kind == "intraday") & (r.grade == g)], 0) for g in "BCDF"]
for h in (5, 10):
    w = r[r.kind == "swing"]; T += [show("swing, all", w, h), show("swing, first three a day", w[w.n < 3], h), show("swing, liquid only", w[w.liq], h)] + [show("swing " + g, w[w.grade == g], h) for g in "ABCD"] + [show("swing fired", w[w.fired == True], h)]
print(pd.DataFrame(T).to_string(index=False))
j = [json.loads(q) for q in open(ROOT / "data/screener/journal.jsonl")]; j = [e for e in j if e["market"] == "idx"]
for e in j: e["outcome"] = None
def load(sym, tf, start): t = sym[4:]; a = pd.DataFrame({k: (P[k][t] if k != "open" else o[t]) for k in ("open", "high", "low", "close", "volume")}).dropna(); a.index = a.index.tz_localize("UTC"); return a
n = learn.resolve(j, loader=load); q = pd.DataFrame([dict(sym=e["symbol"], score=e["score"], n=sum(map(bool, e["confirmations"].values())), r=e["outcome"]["r"], res=e["outcome"]["result"], rr=e["plan"]["rr"]) for e in j if e["outcome"]])
print("journal: IDX lines", len(j), "resolved", len(q), "open", sum(1 for e in j if e.get("plan") and not e["outcome"]), "| mean R", q.r.mean().round(3), "won", (q.r > 0).mean().round(3), q.res.value_counts().to_dict(), "planned reward to risk, median", q.rr.median())
print(q.groupby("n").r.agg(["size", "mean"]).round(2).T.to_string()); print("score against R, rank correlation", q.score.corr(q.r, method="spearman").round(3))
