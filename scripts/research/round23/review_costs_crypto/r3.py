"""Chain of sizes, rival rules, gain by year, coin concentration, one-day-late and other-hour fills, for Big Money Lean as it runs."""
from lib23 import *
end = "2026-12-22"; P = np.load(ME / "data/w_bml_pick.npy").astype(float); FL = flow(); FB = ban(FL, bad); CR = np.load(RS / "round22/review_coin_books_2/data/w_crowd.npy").astype(float); LE = ban((W0["BG"] + W0["Gx"]) / 2, bad)
def runs(W, c, **kw): return {x: acct(W, "gap", x, c, end=end, **kw).ret for x in SIZES}
def chain(own, others, score="sum"):
    """each January the size with the best mean Sharpe over the other books on all earlier days"""
    out, pk = [], []
    for y in sorted(set(own[.05].index.year)):
        a = pd.Timestamp(f"{y}-01-01"); q = {x: np.mean([(lambda p: p.mean() / p.std())(o[x][o[x].index < a]) for o in others if (o[x].index < a).sum() > 200] or [np.nan]) for x in SIZES}
        q = pd.Series(q); b = q.idxmax() if q.notna().any() else .05; pk.append(b); r = own[b]; out.append(r[r.index.year == y])
    return pd.concat(out), pk
def dy(new, old):
    s = old.std() / new.std(); return {y: round(100 * float((new * s - old)[old.index.year == y].sum()), 1) for y in sorted(set(old.index.year))}
for tag, c in (("1x", COST), ("2x", 2 * COST), ("memes .15%", CLOW)):
    rp, rf, rc, rl = (runs(w, c) for w in (P, FB, CR, LE)); print("\n###", tag)
    for nm, W, me, ot in (("BML as it runs", P, rp, (rf, rc)), ("Leans+list", LE, rl, (rf, rc)), ("Flow+list", FB, rf, (rp, rc)), ("Crowd", CR, rc, (rf, rp))):
        o = acct(W, cost=c, end=end).ret; ch, pk = chain(me, ot); f5 = me[.05]
        print(f"{nm:15} from {o.index[0].date()} old {S(o)} | chain {S(ch)} picks {pk} gain {gain(ch, o)} | .05 {S(f5)} gain {gain(f5, o)}"); print("     gain by year, .05:", dy(f5, o), "chain:", dy(ch, o))
        for lb, a in (("0.2% flat band", ("flat", .002)), ("0.1% cost band", ("band", .001)), ("0.2% cost band", ("band", .002)), ("0.4% cost band", ("band", .004))):
            z = acct(W, *a, cost=c, end=end).ret; print(f"     {lb} {S(z)} gain {gain(z, o)}; .05 gap over it {gain(f5, z)}", end=";" if lb[0] != "x" else ""); print()
        z = acct(W, "gap", .05, c, end=end, edge=False).ret; print(f"     same gap, trade to target {S(z)} gain {gain(z, o)}")
        if nm == "BML as it runs" and tag == "1x":
            ch.rename("ret").rename_axis("date").to_csv(ME / "returns_big_money_lean_cost_gap_rebuilt.csv"); lab = pd.read_csv(RS / "round23/costs_crypto/returns_big_money_lean_cost_gap.csv", parse_dates=["date"]).set_index("date").ret; i = ch.index.intersection(lab.index)
            print("     lab file", S(lab), lab.index[0].date(), lab.index[-1].date(), "corr", round(float(np.corrcoef(ch[i], lab[i])[0, 1]), 3), "mine same days", S(ch[i]))
