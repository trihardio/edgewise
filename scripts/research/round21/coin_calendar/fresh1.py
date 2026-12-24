"""Fresh proof for the Reopen Fade: the same notices for coins that had NO perpetual then, so no trade of the book used them. Step 'list' writes what to fetch, step 'test' reads the spot bars."""
import json; from cc import *; import svc1
STOP = set("OKX API THE AND NEW FOR USDT USDC BTC ETH BNB ERC20 BEP20 BEP2 TRC20 KCS OKB UTC NFT BUSD ERC EOS KRC20 BSC OLD TOKEN SWAP TUSD FDUSD WBTC WETH".split())
DONE = r"\b(complet|conclud|has been|have been|finish|now open|resum|reopen)"; NOT = r"campaign|reward|airdrop distribution|competition|promotion|listing vote|futures.*(system|settlement)|bstock|dividend|tokenized"; SW = r"token swap|contract swap|mainnet swap|migrat|rebrand|redenominat|merger|token merge|ticker|token upgrade|crypto migration"
def rows():
    r = []
    for src, ms, t in svc1.R:
        if not re.search(DONE, t, re.I) or re.search(NOT, t, re.I): continue
        if re.search(SW, t, re.I): k = "swap"; m = re.findall(r"\(\s*\$?([A-Z0-9]{1,12})\s*\)", t)
        elif re.search(r"integrat", t, re.I) and re.search(r"deposit|network", t, re.I): k = "net"; m = re.findall(r"[Ii]ntegration of [^(]{1,60}\(\s*([A-Z0-9]{1,12})\s*\)", t)
        else: continue
        r += [(src, ms, k, c, t) for c in dict.fromkeys(m) if c not in STOP]
    e = pd.DataFrame(r, columns=["src", "ms", "kind", "cs", "title"]).sort_values("ms").drop_duplicates(["cs", "ms"]); last, keep = {}, []
    for c, m in zip(e.cs, e.ms): keep.append(m - last.get(c, 0) >= 14 * 86400000); last[c] = m if keep[-1] else last[c]
    e = e[np.array(keep)]; used = pd.read_parquet(D / "reopen_raw.parquet"); used = used[[0 < h < NH and np.isfinite(arr(int(i))[0][int(h)]) for i, h in zip(used.i, used.h)]]; key = {}
    for c, m in zip(used.cs, used.ms): key.setdefault(c, []).append(m)
    return e[[not any(abs(m - k) < 16 * 86400000 for k in key.get(c, [])) for c, m in zip(e.cs, e.ms)]]
if sys.argv[1] == "list":
    e = rows(); e.to_parquet(D / "fresh_ev.parquet"); e.assign(a=(e.ms // 3600000 + 1) * 3600000)[["cs", "a"]].to_csv(D / "fresh.tsv", sep="\t", header=False, index=False); print(len(e), e.groupby(["kind", "src"]).size().to_dict(), pd.to_datetime(e.ms, unit="ms").dt.year.value_counts().sort_index().to_dict())
else:
    e = pd.read_parquet(D / "fresh_ev.parquet"); b, et = arr(BT)[0], arr(ET)[0]; out = []; BC = pd.read_csv(W / "fan/BTC.csv", header=None, usecols=[0, 1]); BC[0] = BC[0].where(BC[0] < 1e14, BC[0] // 1000); BC = BC.set_index(0)[1]
    for x in e.itertuples():
        a = (x.ms // 3600000 + 1) * 3600000; p = None
        for v in ("bn", "kc"):
            f = D / f"fresh/{v}_{x.cs}_{a}.csv"
            if f.exists() and f.stat().st_size: q = pd.read_csv(f, header=None).drop_duplicates(0).set_index(0).sort_index(); p = q[1] if len(q) > 60 and q[2].sum() > 20000 else None
            if p is not None: break
        if p is None: continue
        lag = (p.index[0] - a) / 3600000; h = int(a / 3600000 - T0.timestamp() / 3600)
        if lag > 24: continue            # trading of the new token had not started within a day
        r = dict(cs=x.cs, src=x.src, kind=x.kind, ven=v, ms=a, lag=lag, title=x.title)
        for k in (24, 72, 168, 336):
            s = p.index[0]; t = p[p.index <= s + k * 3600000]; hs = int(s / 3600000 - T0.timestamp() / 3600)
            if hs < 1500 or hs + k >= NH or t.index[-1] < s + (k - 13) * 3600000: r[f"r{k}"] = np.nan; continue
            r[f"r{k}"] = t.iloc[-1] / t.iloc[0] - 1 - .5 * (b[hs + k] / b[hs] - 1) - .5 * (et[hs + k] / et[hs] - 1); r[f"m{k}"] = np.log(t.iloc[-1] / t.iloc[0]) - M[hs + k] + M[hs]
        out.append(r)
    z = pd.DataFrame(out); z["y"] = pd.to_datetime(z.ms, unit="ms").dt.year; z.to_parquet(D / "fresh_res.parquet"); print("with prices", len(z), z.ven.value_counts().to_dict(), "started at once", int((z.lag == 0).sum()))
    def s(q, t): print(f"{t:26s} n {len(q):3d} " + " ".join(f"{k}h {100*q[f'r{k}'].mean():+.1f} med {100*q[f'r{k}'].median():+.1f} (t {q[f'r{k}'].mean()/q[f'r{k}'].std()*q[f'r{k}'].notna().sum()**.5:+.1f}) avgcoin {100*q[f'm{k}'].mean():+.1f} ({q[f'm{k}'].mean()/q[f'm{k}'].std()*q[f'm{k}'].notna().sum()**.5:+.1f}) |" for k in (24, 72, 168, 336)))
    s(z, "all"); s(z[z.lag == 0], "price at once"); [s(q, k) for k, q in z.groupby("kind")]; [s(q, k) for k, q in z.groupby("src")]; [s(q, str(k)) for k, q in z.groupby("y")]; s(z.drop_duplicates("cs"), "one per coin"); w = z.copy(); w[[f"r{k}" for k in (24, 72, 168, 336)]] = w[[f"r{k}" for k in (24, 72, 168, 336)]].clip(-1, 1); s(w, "gains capped at +100%")
