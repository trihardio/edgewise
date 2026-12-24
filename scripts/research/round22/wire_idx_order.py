"""Bring the lab's ranking (picks_idx, "New Three") into the app, and check src/lemma/screener/idx_order.py on it.

    python wire_idx_order.py config    config/round22/idx_new_three.json and the four forests
    python wire_idx_order.py check     my numbers against the lab's newrank.py on the app's own feeds, against the research table, and the test fixture

Each January: `picks_idx/lean.py models <year>`, change YEAR here, then both."""
import json, pathlib, shutil, sys, time
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; LAB = HERE / "picks_idx"; OUT = ROOT / "config/round22"; YEAR = 2027
sys.path[:0] = [str(ROOT / "src"), str(LAB)]
t0 = time.time(); say = lambda *a: print(f"{time.time() - t0:5.0f}s", *a, flush=True)

if sys.argv[1] == "config":
    OUT.mkdir(exist_ok=True); shutil.copyfile(LAB / f"models_{YEAR}.npz", OUT / f"idx_new_three_models_{YEAR}.npz")
    rows = {r["new_grade"]: r for r in json.loads((LAB / "chance.json").read_text(encoding="utf-8"))["rows"] if r["market"] == "any" and r["new_grade"] in "ABCDF"}
    MEAN = {"A": 4.0, "B": 3.5, "C": 0.5, "D": -0.9, "F": -2.9}; UP = {"A": 53, "B": 51, "C": 44, "D": 39, "F": 35}   # review_picks_idx/report.md, "Grades, 2013 on"
    assert all(round(rows[g]["up20"]) == UP[g] for g in UP)   # the lab and the reviewer agree on every hit rate
    (OUT / "idx_new_three.json").write_text(json.dumps({"models": f"idx_new_three_models_{YEAR}.npz", "tested": "bought at the next open, held 20 sessions, after fees and one tick a side; liquid IDX stocks, 2013 to 21 December 2026",
        "all_stocks": {"up20_pct": 39, "mean20_pct": -1.4}, "grades": {g: {"up20_pct": UP[g], "mean20_pct": MEAN[g], "win20_pct": rows[g]["win20"], "loss20_pct": rows[g]["loss20"], "worst_year_pct": round(rows[g]["up20_worst_year"]), "best_year_pct": round(rows[g]["up20_best_year"])} for g in UP}}, indent=1), encoding="utf-8")
    say((OUT / "idx_new_three.json").read_text(encoding="utf-8"))

if sys.argv[1] == "check":
    from lemma.screener import idx_order as io
    from lemma.forwardtest import idx_neural as nn, idx_vote as iv
    import newrank as Q
    last = pd.Timestamp(json.loads(iv.STATE.read_text(encoding="utf-8"))["day"]); days = pd.DatetimeIndex(np.load(LAB / "data/days.npy")); nm = np.load(LAB / "data/names.npy")
    for s in (last, pd.Timestamp("2026-12-21"), pd.Timestamp("2026-12-07"), pd.Timestamp("2026-11-16")):
        c0 = time.time(); p = io._bars(s); m = iv.frames(p, nn.exchange(p)); q = m | io._foreign(m["C"].index); x = io.facts(q); b = float(x.breadth.iloc[0]); four = io.learned(x)
        X, liq = Q.facts(q); names = liq.columns[liq.iloc[-1]]; x0 = np.column_stack([X[k][names].to_numpy(float) for k in Q.FACTS]); f0 = pd.DataFrame(Q.learned(x0, io.models()), names)
        gap = np.nanmax(abs(x0 - x.to_numpy(float)) / np.maximum(1, abs(x0)), axis=0); say(s.date(), "stocks", len(x), list(names) == list(x.index), "| facts off by over 1e-6:", {k: float(g.round(4)) for k, g in zip(Q.FACTS, gap) if g > 1e-6}, "same blanks", bool((np.isnan(x0) == x.isna().to_numpy()).all()), "| breadth", round(b, 3))
        u = io.units(m).iloc[-21:]; moved = [n for n in x.index if (u[n] / u[n].iloc[-1] - 1).abs().max() > .02]; day = nn.facts(m, nn.FIXED["sectors"]); mixed = nn.score(day); nets = mixed - .25 * day["smooth"].rank(pct=True)[mixed.index]
        if s == last: vote = io._votes(m, s).reindex(x.index).fillna(0.)
        else:   # the voters live only from 22 December: the table's own weights for older sessions
            i = int(days.get_loc(s)); tab = pd.read_parquet(LAB / "data/uni.parquet", columns=["i", "j", "neural", "vote"], filters=[("i", "==", i)]).merge(pd.read_parquet(LAB / "data/ml2_lean.parquet", filters=[("i", "==", i)]), on=["i", "j"]); tab.index = [f"{nm[j]}.JK" for j in tab.j]; vote = tab.vote.reindex(x.index).fillna(0.)
        mine = io.rank(mixed, vote, four); lab = Q.rank(mixed, vote, f0, b); j = mine.index
        say("   split or rights issue in 20 sessions:", moved, "| same grade as newrank.py", round(float((mine.grade == lab.grade.reindex(j)).mean()), 4), "| seconds", round(time.time() - c0, 1))
        print("      first six", [(n[:4], r.grade, int(r.votes)) for n, r in mine.head(6).iterrows()], "grades", mine.grade.value_counts().sort_index().to_dict())
        if s != last:
            T = Q.rank(tab.neural, tab.vote.fillna(0.), tab[list(Q.GOALS)], b); k = mine.index.intersection(T.index); print("      against the research table:", len(k), "stocks in both, table", len(T), "| rank correlation of the scores", {**{g: round(float(four.loc[k, g].corr(tab.loc[k, g], method="spearman")), 3) for g in Q.GOALS}, "nets": round(float(nets.reindex(k).corr(tab.neural[k], method="spearman")), 3), "with strength": round(float(mixed.reindex(k).corr(tab.neural[k], method="spearman")), 3)}, "| same votes", round(float((mine.votes[k] == T.votes[k]).mean()), 3), "same grade", round(float((mine.grade[k] == T.grade[k]).mean()), 3), "| of the table's A and B", int(T.grade.isin(["A", "B"]).sum()), "mine give A or B to", int(mine.grade.reindex(T.index[T.grade.isin(["A", "B"])]).isin(["A", "B"]).sum()))
        if s == last:   # fixture: 48 real stocks without a split, and what the lab's own code says about them
            c = [n for n in list(mine.index[:12]) + list(mine.index[12::6]) if n not in moved][:48]; F = {k: q[k].reindex(columns=c).iloc[-275:].astype("float32") for k in ("C", "H", "R", "V", "prev", "net", "val")}; F["X"] = q["X"].iloc[-275:]
            X, liq = Q.facts(F); e = np.column_stack([X[k][c].to_numpy(float) for k in Q.FACTS]); assert liq.iloc[-1].all(); f = pd.DataFrame(Q.learned(e, io.models()), c); r = Q.rank(mixed[mixed.index.intersection(c)], vote[c], f, .5); path = ROOT / "tests/fixtures/round22/idx_order.npz"; path.parent.mkdir(exist_ok=True)
            np.savez_compressed(path, names=np.array(c), days=F["X"].index.values, X=F["X"].to_numpy(), **{k: F[k].to_numpy() for k in ("C", "H", "R", "V", "prev", "net", "val")}, neural=mixed.reindex(c).to_numpy(), vote=vote[c].to_numpy(), facts=e, four=f.to_numpy(), order=np.array(r.index, "U8"), votes=r.votes.to_numpy(), grade=np.array(r.grade, "U1")); say("   fixture", path.stat().st_size // 1000, "KB")
    say("done")
