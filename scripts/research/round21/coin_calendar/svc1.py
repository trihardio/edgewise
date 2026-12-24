"""Exchange service notices from four venues (Binance, OKX, KuCoin, Bybit): token swaps and network upgrades, 'will support' against 'completed / deposits open again'. The coin after each kind, fills one hour after the notice."""
from cc import *
def tick(t):
    a = set(re.findall(r"\(\s*\$?([A-Z0-9]{1,12})\s*\)", t)); w = set(re.findall(r"\b[A-Z0-9]{3,12}\b", t)) - set("USDT USDC NFT API ETH BTC BNB ERC20 BEP20 BEP2 TRC20 UTC AMA THE AND NEW FOR ONE GAS KCS OKB OKT HOT KEY DOWN OPEN TOKEN SWAP WILL FUTURES MAINNET".split())
    r = {x for x in a if x in base} or {x for x in w if x in base}; return r - {"USDC", "USDT"}
R = []
n = pd.concat([pd.read_csv(f, sep="\t", header=None, names=["cat", "ms", "code", "title"], quoting=3, dtype=dict(code=str)) for f in sorted((W / "notice").glob("*.tsv")) if f.stem.isdigit()]).drop_duplicates("code").dropna(subset=["title"]); R += [("binance", int(m), t) for m, t in zip(n.ms, n.title)]
o = pd.read_csv(D / "okx/all.tsv", sep="\t", header=None, names=["ty", "p", "bp", "title", "url"], quoting=3); R += [("okx", int(b) if int(p) < 1677900000000 else int(p), str(t)) for p, b, t in zip(o.p, o.bp, o.title)]
k = pd.read_csv(D / "kc/all.tsv", sep="\t", header=None, names=["ms", "title", "desc"], quoting=3); R += [("kucoin", int(m), str(t)) for m, t in zip(k.ms, k.title)]
for f in ("maintenance_updates", "new_crypto", "delistings"):
    b = pd.read_csv(W / f"bybit/{f}.tsv", sep="\t", header=None, quoting=3, on_bad_lines="skip"); R += [("bybit", int(m), str(t)) for m, t in zip(b[1], b[5]) if int(m) > 0]
e = pd.DataFrame(R, columns=["src", "ms", "title"]).drop_duplicates(["src", "title", "ms"]); t = e.title.str
e["swap"] = t.contains(r"token swap|contract swap|migrat|rebrand|redenominat|mainnet swap|token merge|token upgrade|ticker", case=False); e["up"] = t.contains(r"network upgrade|hard ?fork|mainnet upgrade|network \S+ upgrade", case=False) & ~e.swap; e["dep"] = t.contains(r"deposit|withdraw|wallet maintenance", case=False) & ~e.swap & ~e.up
e["done"] = t.contains(r"complet|has been|concluded|finish|reopen|resum|now open|re-open|are open|is open", case=False); e = e[e.swap | e.up | e.dep]; e["cs"] = e.title.map(tick); e = e.explode("cs").dropna(subset=["cs"]); e["i"] = e.cs.map(base).astype(int); e["ts"] = pd.to_datetime(e.ms, unit="ms", utc=True); e["h"] = np.ceil(e.ms / 3.6e6 - T0.timestamp() / 3600 + .02).astype(int); e = e.sort_values("h"); e["kind"] = np.where(e.swap, "swap", np.where(e.up, "up", "dep")); e.drop(columns=["swap", "up", "dep"]).to_parquet(D / "svc_ev.parquet")
BAD = {int(a): b for a, b in __import__("json").load(open(D / "bad_jumps.json")).items()}
def first(q, gap=14 * 24):
    last, keep = {}, []
    for i, h in zip(q.i, q.h): keep.append(h - last.get(i, -10**9) >= gap); last[i] = h if keep[-1] else last[i]
    return q[np.array(keep, bool)]
def ok(q): return q if not len(q) else q[[not any(h - 170 <= j <= h + 340 for j in BAD.get(int(i), [])) for i, h in zip(q.i, q.h)]]
if __name__ == "__main__":
    print(e.groupby(["kind", "done", "src"]).size().to_dict()); L = lambda q, t: line(q, t, (168, 24), (6, 24, 72, 168))
    for kd in ("swap", "up", "dep"):
        for dn in (False, True):
            q = ok(panel(first(e[(e.kind == kd) & (e.done == dn)]))); L(q, f"{kd} {'DONE' if dn else 'will'}"); [L(ok(panel(first(e[(e.kind == kd) & (e.done == dn) & (e.src == s)]))), f"   {s}") for s in ("binance", "okx", "kucoin", "bybit")]
            if kd != "dep":
                for y, g in q.groupby("y"): L(g, f"      {y}")
            for H in (72, 168): T = [(h, g.sum()) for i, h in zip(q.i, q.h) if h + H < NH - 30 and (g := trade(int(i), int(h), H, -1)) is not None]; tline(np.array(T), f"   short {H}h {kd} {dn}")
