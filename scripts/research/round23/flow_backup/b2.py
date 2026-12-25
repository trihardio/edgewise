"""The Backup Book in the plan: in Lean's place, in Flow's place, beside both; one coin account of Flow plus Backup netted; crash of 10 October 2025 from the real positions."""
from p0 import *
sys.modules.pop("lib"); sys.path.insert(0, str(RS / "round22/review_coin_books_2")); import lib as V          # the plan loads another module called lib
q = np.load(D / "b1_w.npz"); W, F = q["W"].astype(float), q["flow"].astype(float); d = V.days
O = RS / "round17/data"; o, h, l = (pd.read_parquet(O / f"{k}.parquet") for k in ("open", "high", "low")); t = pd.Timestamp("2025-10-10", tz=o.index.tz); ky = {c.split(":")[-1]: c for c in o.columns if c.lower().startswith("binance")}
def crash(w):
    s = pd.Series(w, V.C); s = s[s.abs() > 1e-6]; s = s[[c in ky and np.isfinite(o.loc[t, ky[c]]) for c in s.index]]; k = [ky[c] for c in s.index]; up, dn = ((x.loc[t, k] / o.loc[t, k] - 1).to_numpy(float) for x in (h, l)); v = s.to_numpy(); return float(-(np.where(v > 0, v * dn, v * up)).sum()), float(np.abs(v).sum())
def scaled(M0, tv, mg, start="2022-06"):
    b = V.account(M0, .0005); k = (tv / 365 ** .5 / b.rolling(60, min_periods=40).std().shift(1)).ewm(span=5).mean().reindex(d).fillna(0).to_numpy(); g = np.abs(M0).sum(1); W1 = M0 * np.minimum(k, mg / np.maximum(g, .05))[:, None]; i = d.get_loc(pd.Timestamp("2025-10-10")); c, gg = crash(W1[i]); a, a2 = V.account(W1, .0005)[start:"2026-11-30"], V.account(W1, .0005, 2.)[start:"2026-11-30"]; g = np.abs(W1[(d >= start) & (d <= "2026-11-30")]).sum(1); return a, a2, c, float(np.percentile(g, 95)), g.mean()
S = {}
for nm, M0, tv, mg in (("bk15", W, .15, 1.5), ("bk20", W, .20, 2.), ("flow04", F, .15, 2.), ("one20", None, .20, 2.), ("one25", None, .25, 2.5)):
    if M0 is None: rb, rf = (V.account(x, .0005).rolling(120, min_periods=60).std().shift(1).reindex(d).ffill() for x in (W, F)); a, b = (1 / rb).fillna(0).to_numpy(), (1 / rf).replace(np.inf, 0).fillna(0).to_numpy(); s = np.maximum(a + b, 1e-9); M0 = W * (a / s)[:, None] + F * (b / s)[:, None]
    a, a2, c, gp, gm = scaled(M0, tv, mg); line(nm, a, a2); print(f"     crash at the worst prices {100*c:.0f}%, gross mean {gm:.2f}, 95% day {gp:.2f}"); add(nm, a, a2, h=.5, crash=c, g=gp); S[nm] = a; S[nm + "|2x"] = a2
pd.DataFrame(S).to_parquet(D / "b2.parquet"); sw = lambda **m: [m.get(n, n) for n in M.N6]; no = [n for n in M.N6 if M.PL[n] != "cr"]
menus = {"bk15 for lean": sw(lean_two="bk15"), "bk20 for lean": sw(lean_two="bk20"), "bk20 for flow": sw(flowc="bk20"), "bk20 beside both": M.N6 + ["bk20"], "bk20 for both": no + ["bk20"], "one20 for both": no + ["one20"], "one25 for both": no + ["one25"], "no crypto": no}
qq, T, D_ = judge(menus); print(qq[["name", "fc", "gross", "L", "money"]].iloc[:9 * 2].to_string(index=False)); print(T.loc[["flowc", "lean_two", "bk15", "bk20", "flow04", "one20", "one25"], ["years", "mean", "vol", "a", "b", "plan", "x2"]].round(3).to_string()); judge({k: v for k, v in menus.items() if "for lean" in k or k == "bk20 for both"}, zero=("flowc",), D=D_); log([["plan", f"{r['name']}|{r.fc}", r.plan, "", r.bad, r.added] for _, r in qq.iterrows()])
