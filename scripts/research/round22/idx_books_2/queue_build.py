"""Closing order queue and day-average price on the engine's grid -> data/q.npz (Q = bid volume less offer volume over their sum at the close; VW = value / volume in the adjusted money of the panel; FT = first trade over the panel's open)."""
import glob, gzip, json
from eng import *
s = D("new"); pos = {n[:4]: j for j, n in enumerate(s.names)}; c = ["date", "code", "close", "volume", "value", "bid_vol", "offer_vol", "first", "open"]; L = []
for f in sorted(glob.glob(str(RR / "round18/idx_new/cache/ss_2*.parquet"))): L.append(pd.read_parquet(f, columns=c))
K = dict(StockCode="code", Close="close", Volume="volume", Value="value", BidVolume="bid_vol", OfferVolume="offer_vol", FirstTrade="first", OpenPrice="open"); empty = 0
for f in sorted((ME / "data/ss").glob("2*.gz")):
    r = json.loads(gzip.decompress(f.read_bytes())).get("data") or []
    if not r: empty += 1; continue
    x = pd.DataFrame(r)[list(K)].rename(columns=K); x["date"] = pd.Timestamp(f.name[:8]); L.append(x)
A = pd.concat(L, ignore_index=True); A["date"] = pd.to_datetime(A.date); A["code"] = A.code.str.strip(); A = A.drop_duplicates(["date", "code"]); print("rows", len(A), "days", A.date.nunique(), "days without data (holidays)", empty, A.date.min().date(), A.date.max().date())
i = s.days.get_indexer(A.date); j = A.code.map(pos).fillna(-1).astype(int).to_numpy(); k = (i >= 0) & (j >= 0); G = {}
for n in ("bid_vol", "offer_vol", "volume", "value", "first", "open", "close"): g = np.full((s.T, s.N), np.nan, "float32"); g[i[k], j[k]] = A[n].to_numpy(float)[k]; G[n] = g
b, o = G["bid_vol"], G["offer_vol"]
with np.errstate(invalid="ignore", divide="ignore"):
    Q = np.where(b + o > 0, (b - o) / (b + o), np.nan).astype("float32"); C, R = np.array(s.a["C"]), np.array(s.g("R")); adj = C / R; VW = np.where(G["volume"] > 0, G["value"] / G["volume"], np.nan) * adj; ok = np.isfinite(C); VW = np.where((VW / C > .6) & (VW / C < 1.6), VW, np.nan)
np.savez(ME / "data/q.npz", Q=Q, VW=VW.astype("float32"), DV=(b - o) / np.maximum(1, pd.DataFrame(G["volume"]).rolling(20, min_periods=10).mean().to_numpy("float32")))
pool = np.array(s.g("pool")); O, F = np.asarray(s.a["O"]), np.asarray(s.a["F"]); same = np.zeros(O.shape, bool); same[1:] = np.abs(O[1:] / F[:-1] - 1) < 1e-6
print("year | liquid stocks a day | share with a queue | share with a day average | mean queue | day average over close | open equal to the last close | exchange prints a first trade | first trade over the panel's open")
for Y in range(2019, 2027):
    m = (s.yr == Y)[:, None] & pool; ft = (G["first"] * adj / O)[m]; ft = ft[np.isfinite(ft) & (ft > 0)]; print(Y, round(m[s.yr == Y].sum(1).mean()), round(float(np.isfinite(Q[m]).mean()), 3), round(float(np.isfinite(VW[m]).mean()), 3), round(float(np.nanmean(Q[m])), 3), round(float(np.nanmedian((VW / C)[m])), 4), round(float(same[m].mean()), 3), round(float((G["first"][m] > 0).mean()), 3), (round(float(np.median(ft)), 4), round(float((np.abs(ft - 1) < .001).mean()), 3)) if len(ft) else "")
