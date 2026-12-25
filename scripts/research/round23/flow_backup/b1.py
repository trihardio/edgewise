"""The Backup Book: every reviewed coin book that does not read taker buying (lean with both crowds, fade of Bybit's crowd, Gate crowd, Miner, Winner Picker) as target positions in ONE account at 04:00 UTC, netted, equal risk by each part's own last 120 days. Reviewer's prices of round 22, memecoins 1% a side, do-not-hold list."""
import io, contextlib
from c import *
sys.path[:0] = [str(CB), str(RS / "round22/review_coin_books_2")]
import lib as V, books as BK
d, C = V.days, V.C; T, N = len(d), len(C); bad = np.load(V.H / "data/w.npz")["bad"]; y = np.load(D / "y1.npz"); J = {c: j for j, c in enumerate(C)}
def put(W, days, cols, nm):
    out = np.zeros((T, N)); i = d.get_indexer(pd.DatetimeIndex(days)); j = np.array([J.get(str(c).split(":")[-1], -1) for c in cols]); out[np.ix_(i[i >= 0], j[j >= 0])] = np.asarray(W)[np.ix_(i >= 0, j >= 0)]; g = np.abs(W).sum(); print(f"{nm}: {100*np.abs(np.asarray(W)[:, j >= 0]).sum()/g:.0f}% of its positions are in the panel, last day {pd.DatetimeIndex(days)[-1].date()}"); return out
P_ = {"lean": y["same, both crowds for B"].astype(float), "fade": y["fade Bybit crowd"].astype(float)}
Z = np.load(D / "gate.npz"); P_["gate"] = put(Z["W_J_100"], Z["idx"], Z["cols"], "gate"); B = BK.load("miner"); P_["miner"] = put(B["W"], B["d"], B["cols"], "miner"); B = BK.load("picker_avg"); P_["picker"] = put(B["W"], B["d"], B["cols"], "picker"); del B
f = BK.load("flow"); fw = put(f["W"], f["d"], f["cols"], "flow (for comparison)"); del f
if __name__ == "__main__":
    P_ = {k: V.ban(w, bad) for k, w in P_.items()}; r = {k: V.account(w, .0005) for k, w in P_.items()}; [line(k, x["2022":]) for k, x in r.items()]; R1 = pd.DataFrame(r); on = pd.DataFrame({k: pd.Series(np.abs(w).sum(1) > 0, d) for k, w in P_.items()}).reindex(R1.index); R1 = R1.where(on); print(R1["2024":].corr().round(2).to_string())
    v = R1.rolling(120, min_periods=60).std().shift(1); w = (1 / v).where(on); w = w.div(w.sum(axis=1), axis=0).reindex(d).ffill().fillna(0); M_ = sum(w[k].to_numpy()[:, None] * P_[k] for k in P_); print("netted gross", round(np.abs(M_[d >= "2024"]).sum(1).mean(), 2), "against", round(sum(w[k].to_numpy() * np.abs(P_[k]).sum(1) for k in P_)[d >= "2024"].mean(), 2))
    out = {}; rows = []
    for tv, mg in ((.15, 1.5), (.15, 2.), (.20, 2.), (.25, 2.5)):
        base = V.account(M_, .0005); k = (tv / 365 ** .5 / base.rolling(60, min_periods=40).std().shift(1)).ewm(span=5).mean().reindex(d).fillna(0).to_numpy(); g = np.abs(M_).sum(1); k = np.minimum(k, mg / np.maximum(g, .05)); W = M_ * k[:, None]
        a, b = V.account(W, .0005)["2022-06":], V.account(W, .0005, 2.)["2022-06":]; s = line(f"backup book, swings {tv:.0%}, gross at most {mg}", a, b); print("     gross mean", round(np.abs(W[d >= "2022-06"]).sum(1).mean(), 2)); out[f"{tv}|{mg}"] = a; out[f"{tv}|{mg}|2x"] = b; rows.append(["backup book", f"{tv}|{mg}", round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), ""])
    pd.DataFrame(out).to_parquet(D / "b1.parquet"); np.savez_compressed(D / "b1_w.npz", W=(M_).astype(np.float32), flow=fw.astype(np.float32)); log(rows)
    fr = V.account(fw, .002); x = out["0.2|2.0"]; print("with the Flow Book: daily", round(x.corr(fr), 2), "weekly", round(x.resample("W").sum().corr(fr.reindex(x.index).resample("W").sum()), 2))
