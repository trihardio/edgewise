"""Match-day short in listed football clubs. A ridge regression refit every January on all earlier matches of 15 clubs predicts the fall from the last close before kick-off to the next close after the match.
Everything it uses is known at the close of the day BEFORE the sale. Short only names that can be borrowed (BVB, JUVE, SSL, MANU); costs per side below; borrow 4% a year."""
import warnings; warnings.filterwarnings("ignore"); import re, sys
from foot1 import *
COST = {"BVB.DE": .0020, "JUVE.MI": .0025, "SSL.MI": .0035, "MANU": .0010, "AJAX.AS": .0060}; FTT = {"JUVE.MI": .001}; LIQ = ["BVB.DE", "JUVE.MI", "SSL.MI", "MANU"]
def kd(lg, sea):
    s = f"{lg} {sea}"
    if "Friend" in s: return "friendly"
    if re.search("Champions League", s): return "ucl"
    if re.search("Europa|Conference|UEFA Cup|Cup Winners", s): return "uel"
    if re.search("Cup|Pokal|Coppa|Taça|Coupe|Shield|Trophy|KNVB|Supercoppa", s): return "cup"
    return "league"
def table():
    m = load(); m["kind"] = [kd(a, b) for a, b in zip(m.lg, m.sea)]; m = m.sort_values(["s", "ko"]).reset_index(drop=True); out = []
    for s, g in m.groupby("s"):
        p = px(s); ex = s.split(".")[-1] if "." in s else "US"; L = np.log(px(X[ex][2]).c.reindex(p.index, method="ffill")).values; c = np.log(p.c.values); a = g.a.values; g = g.copy(); rel = c - L; v = (p.v * p.c0).values; sd = pd.Series(np.diff(c, prepend=c[0])).rolling(60).std().values
        g["u5"] = rel[a - 1] - rel[a - 6]; g["u20"] = rel[a - 1] - rel[a - 21]; g["u1"] = rel[a - 1] - rel[a - 2]; g["vr"] = [np.log((np.nanmean(v[i - 5:i]) + 1) / (np.nanmean(v[max(0, i - 65):i - 5]) + 1)) for i in a]; g["sd"] = sd[a - 1]; g["m5"] = L[a - 1] - L[a - 6]
        pts = np.where(g.res > 0, 3, np.where(g.res == 0, 1, 0)); g["form"] = pd.Series(pts, g.index).shift(1).rolling(5, min_periods=1).mean().fillna(1.5); g["mem"] = g.cc.shift(1).rolling(20, min_periods=8).mean(); out.append(g)
    m = pd.concat(out, ignore_index=True); m = m[(m.kind != "friendly") & ~m.flat & (m.gap <= 6) & (m.ko.dt.year >= 2004)]; m["ko_eu"] = (m.kind.isin(["ucl", "uel"]) & m.ko.dt.month.between(2, 6)); m["late"] = m.ko.dt.month.isin([4, 5]); m["y"] = m.day.dt.year; m["tr"] = m.s.str.endswith(".IS"); m["liq"] = m.s.isin(LIQ); m["mem"] = m.mem.fillna(-.003)
    return m.drop_duplicates(["s", "a", "b"]).sort_values("day").reset_index(drop=True)
def XM(m): k = m.kind; u = m.u5.clip(-.2, .2); return np.column_stack([k == "ucl", k == "uel", k == "cup", m.ko_eu, m.late, m.ha == "home", u, u.clip(0) , u.clip(0) * k.isin(["ucl", "uel"]), m.u20.clip(-.4, .4), m.u1.clip(-.1, .1), m.vr.clip(-2, 3), m.sd.clip(0, .06), m.form, m.mem.clip(-.02, .02), m.tr, m.gap, m.m5.clip(-.1, .1)]).astype(float)
if __name__ == "__main__":
    m = table(); X_ = np.nan_to_num(XM(m)); y = m.y.values; t = (-m.cc).clip(-.15, .15).fillna(0).values; m["pred"] = np.nan
    for k in range(2010, 2028):
        tr = y < k; mu, sd = X_[tr].mean(0), X_[tr].std(0) + 1e-6; A = (X_ - mu) / sd; w = np.linalg.solve(A[tr].T @ A[tr] + 300 * np.eye(A.shape[1]), A[tr].T @ (t[tr] - t[tr].mean()))
        if k < 2027: m.loc[y == k, "pred"] = (t[tr].mean() + A @ w)[y == k]
    print("weights 2027", {n: round(float(1e4 * a), 1) for n, a in zip("ucl uel cup ko_eu late home u5 u5+ u5+eu u20 u1 vr sd form mem turk gap m5".split(), w)}, "mean", round(1e4 * t.mean(), 1)); m.to_parquet(D / "foot2.parquet")
    q = m[m.pred.notna()]
    for nm, g in (("all clubs", q), ("not Turkish", q[~q.tr]), ("liquid four", q[q.liq])):
        z = g.groupby(pd.cut(g.pred, [-1, 0, .002, .004, .006, .01, .015, 1]), observed=True).cc.agg(["mean", "size"]); print(nm, "excess move by expected fall:", {str(a): (round(100 * b["mean"], 2), int(b["size"])) for a, b in z.iterrows()})
    L_ = q[q.liq].copy(); L_["c"] = L_.s.map(COST) * 2 + L_.s.map(FTT).fillna(0) + .04 * L_.gap / 365; L_["net"] = -L_.raw - L_.c; L_["neth"] = -(np.exp(L_.cc) - 1) - L_.c - .0004
    for th in (0, .002, .004, .006):
        g = L_[L_.pred > L_.c + th]; dd = g.groupby("day")[["net", "neth"]].mean(); print(f"liquid four, expected fall beats cost by {th}: n {len(g)} days {len(dd)} net {100*g.net.mean():+.2f}% (t {dd.net.mean()/dd.net.std()*len(dd)**.5:+.1f}) hedged {100*g.neth.mean():+.2f}% (t {dd.neth.mean()/dd.neth.std()*len(dd)**.5:+.1f}) win {100*(g.neth>0).mean():.0f}%", {int(a): round(100 * b, 1) for a, b in g.groupby("y").neth.sum().items()})
    g = L_[L_.pred > L_.c + .002]; print("by club", (100 * g.groupby("s").neth.agg(["mean"])["mean"]).round(2).to_dict(), g.s.value_counts().to_dict()); print(g.nlargest(12, "net")[["s", "day", "lg", "opp", "raw", "pred", "gf", "ga"]].to_string(index=False)); print(g.nsmallest(5, "net")[["s", "day", "lg", "opp", "raw", "pred", "gf", "ga"]].to_string(index=False))
