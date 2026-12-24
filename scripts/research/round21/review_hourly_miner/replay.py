"""Lab's saved yearly targets -> reviewer's account on reviewer's raw prices and funding. Also December from raw, scale by past only, own account settings choice."""
from my_run import *
from my_run import _mm
LD = ME.parent / "hourly_miner/data"; pos = {s: i for i, s in enumerate(syms)}
SIX = ["m_all_1_0_0", "m_all_2_0_0", "m_all_5_0_0", "m_all_6_0_0", "m_wk_8_0_0", "m_wk_9_0_0"]
def labsum(bags, li):
    out = np.zeros((G, N), np.float32); miss = set()
    for Y in range(2021, 2027):
        c = json.load(open(LD / f"c{Y}/meta.json"))["cols"]; id_ = pd.DatetimeIndex(np.load(LD / f"c{Y}/idx.npy")); x = 0
        for b in bags: x = x + np.load(LD / b / f"{Y}.npy", mmap_mode="r")[li].astype(np.float32) / 100
        t = (id_ - pd.Timestamp("2020-01-01")) // pd.Timedelta("1h"); t = np.asarray(t); k = (t % 4 == 3) & (id_.year == Y) | (t % 4 == 3) & (id_ == pd.Timestamp(f"{Y-1}-12-31 23:00")); q = (t[k] + 1) // 4; o = q < G
        cc = [pos.get(s, -1) for s in c]; miss |= {s for s, i in zip(c, cc) if i < 0}; cc = np.array(cc); u = cc >= 0; out[np.ix_(q[o], cc[u])] = x[k][o][:, u]
    return out, miss
def shape(x, sm):
    if sm: x = pd.DataFrame(x).ewm(halflife=sm / 4, adjust=False).mean().to_numpy(np.float32) * (x != 0)
    return norm(x)
if __name__ == "__main__":
    ls = pd.read_csv(ME.parent / "hourly_miner/returns_six.csv", index_col=0, parse_dates=True).ret; ls.index = ls.index.tz_localize("UTC")
    x02, miss = labsum(SIX, 0); print("coins the lab holds that my panel lacks", miss); z = norm(x02); np.save(D / "lab_six_0.2.npy", z); res = {}
    a = account(z, .015, 0); b = account(z, .006, 1); d = pd.concat([a["2022":"2025"], b["2026"]]); print("lab targets, my account", stats(d)); j = pd.concat([d, ls], axis=1).dropna(); print("daily correlation with lab file", round(j.corr().iloc[0, 1], 4), "mean abs gap", round((j.iloc[:, 0] - j.iloc[:, 1]).abs().mean() * 1e4, 2), "bp")
    for li, lam in enumerate(LAMS := (.2, .5, 1.)):
        x = x02 if li == 0 else labsum(SIX, li)[0]
        for sm in (0, 24, 72):
            z = shape(x, sm)
            for bd in (.001, .003, .006, .01, .015):
                for e in (0, 1): res[(lam, sm, bd, e)] = account(z, bd, e)
    d2, ch = chain(res); print("yearly choice on my account (hourly clock only)", ch, stats(d2)); q = [stats(v)["sh"] for v in res.values()]; print("Sharpe of every setting 2022-26 min/median/max", min(q), np.median(q), max(q))
