"""Step 6: why the lab gets +0.7 and I get +0.3. a) March 2020 in both overlays. b) the lab's own simulator with the same random draws (its base holds the overlay at size nil)."""
import sys; sys.dont_write_bytecode = True
from acct import *
L = R23 / "night_overlays"; lo = pd.read_csv(L / "returns_overlooked_third_on_margin.csv", index_col=0, parse_dates=True).iloc[:, 0].reindex(DT).fillna(0).to_numpy(); q = np.load(ME / "data/r3.npz"); mo = q["1xov"]
m = (DT >= "2020-02-19") & (DT <= "2020-04-01"); f = lambda x, m: round(100 * (np.prod(1 + x[m]) - 1), 2)
t, d, sc, ch = load(); R, dk, en, dy, on = base(); r, ov, I = account(t, d, sc, ch, dk, en, dy)
z = np.load(L / "data/careful.npz"); vL = z["v_1_1"]; print("20 Feb to 18 Mar 2020: lab", f(lo, (DT > "2020-02-19") & (DT <= "2020-03-18")), "mine", f(mo, (DT > "2020-02-19") & (DT <= "2020-03-18")), "| to 1 Apr", f(lo, m), f(mo, m), "| invested on 19 Feb: lab", (vL[DT == "2020-02-19"] / 3).round(3), "mine", I["inv"][DT == "2020-02-19"].round(3), "mean since 2016", (vL[A16:ZZ].mean() / 3).round(3), I["inv"][A16:ZZ].mean().round(3))
print(pd.DataFrame(dict(lab=100 * lo, mine=100 * mo, invL=vL / 3, inv=I["inv"], iwm=100 * IWM), index=DT)[(DT > "2020-03-05") & (DT <= "2020-03-20")].round(2).to_string())
sys.path.insert(0, str(L)); import port as P
from port import *
fin = lambda c, S=1 / 3: P.V.make("over5", S, cost=c, small=.5, dayfirst=.1, careful=1)
for a in ("steady", "aggressive"):
    cap, fc, fu = ACC[a]; q = {"o1": (fin(1.), fin(2.))}; res = []
    for size in (0., 1.):
        OVER.clear(); EX["x"] = pd.Series(q["o1"][0]["day"], P.V.DI) * size if size else None; w = put(*W, NEW, cap, fc, fu, small=.5); w = margin(w, "o1", ser_(q["o1"][0]["ret"], "o1"), ser_(q["o1"][1]["ret"], "o1"), .5, size); res.append(row(w, "x", NEW + ["dayh", "o1"], cap, fc, fu, "net", KEEP[a])); 
    b, r = res; print(a, "lab's simulator, same draws: base", b["plan"], b["bad"], "with", r["plan"], r["bad"], "ADDED", add(r, b), "2x", add(r, b, True), flush=True); OVER.clear(); EX["x"] = None
