"""BNB is the ticket to Binance's free-token programs. What does it do (against BTC and ETH) around each notice of a Launchpool, HODLer airdrop, Megadrop, Launchpad, burn?"""
from notice_ev import *
T0 = pd.Timestamp("2019-12-01", tz="UTC"); op = np.load(S / "open.npy", mmap_mode="r"); NH = op.shape[1]; X = {k: np.log(np.asarray(op[base[k]], np.float64)) for k in ("BNB", "BTC", "ETH")}; rel = X["BNB"] - .5 * (X["BTC"] + X["ETH"]); H = (1, 6, 24, 72, 120, 168, 336)
K = dict(launchpool=r"introducing .*launchpool|on binance launchpool", hodler=r"hodler airdrop.*(introducing|page)|introducing .*hodler|binance hodler airdrops", megadrop=r"megadrop", launchpad=r"launchpad", alpha=r"binance alpha", listing=r"^binance will list", burn=r"bnb burn|auto-burn", yields=r"yield arena", allpool=r"launchpool|hodler airdrop|megadrop|launchpad")
for k, p in K.items():
    t = T[T.title.str.lower().str.contains(p, regex=True)]; h = np.unique(np.ceil((t.ms / 1000 - T0.timestamp()) / 3600 + 1 / 60).astype(int)); h = h[(h > 1900) & (h < NH - 340)]; h = h[np.isfinite(rel[h]) & np.isfinite(rel[h - 24])]
    h = h[np.insert(np.diff(h) > 24, 0, True)]; yr = pd.DatetimeIndex(T0 + pd.to_timedelta(h, "h")).year
    s = " ".join(f"{b}h {100*(rel[h+b]-rel[h]).mean():+.2f}({(rel[h+b]-rel[h]).mean()/(rel[h+b]-rel[h]).std()*len(h)**.5:+.1f})" for b in H); r = rel[h + 72] - rel[h]; print(f"{k:11s} n {len(h):3d} pre24 {100*(rel[h]-rel[h-24]).mean():+.2f} {s} | 72h by year", {int(y): (round(100 * r[yr == y].mean(), 1), int((yr == y).sum())) for y in np.unique(yr)})
b = rel[1900:NH - 72]; b = b[np.isfinite(b)]; print("drift per 72 h, all hours", round(100 * np.nanmean(rel[1972:] - rel[1900:-72]), 2))
