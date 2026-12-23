"""Everything the paper books tw_sales_main and tw_sales_tpex take from the research (src/lemma/forwardtest/tw_sales.py). From the project root:

    PYTHONPATH=src .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore scripts/research/round20/wire_tw_sales.py <step>

pick     the January choices for 2026 and 2027: the lab's procedure (best Sharpe of 27 versions on the months before) on the reviewer's books
         (review_asia_stocks/final.py: dead names' real sales in, late filers out from 2026) -> config/round20/tw_sales.json
seed     25 months of sales to November 2026 -> config/round20/tw_sales.npz
check    the live module on the reviewer's own arrays, every month since 2007 (main) and 2015 (TPEx): same names, same weights
fixture  tests/fixtures/round20/tw_sales.npz: months of 2026 with the reviewer's names and weights
"""
import json, os, pathlib, sys
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; CFG = ROOT / "config/round20"; REV = HERE / "review_asia_stocks"
STEP = sys.argv[1]; sys.argv = ["x"]; os.chdir(REV); sys.path.insert(0, str(REV))
import core
from dead import fm
from lemma.forwardtest import tw_sales as tw
LATE = "2881 2882 2891 2885 2886 2887 2892 2880 2883 5880 2832 2850 2851 2852 2816 2867 2905 2207".split()  # final.py
BOARD = {"main": ("sii", 2004, 2007), "tpex": ("otc", 2012, 2015)}
# TWSE's holiday list for 2027 (rwd/zh/holidaySchedule), read on 24 December 2026; 25 December 2026 is Constitution Day, as in that list
SHUT = "2026-12-25 2027-01-01 2027-02-02 2027-02-03 2027-02-04 2027-02-05 2027-02-08 2027-02-09 2027-02-10 2027-03-01 2027-04-05 2027-04-06 2027-04-30 2027-06-09 2027-09-15 2027-09-28 2027-10-11 2027-10-25 2027-12-24 2027-12-31".split()


def reviewed(board):
    """The reviewer's arrays and scores as final.py makes them."""
    A = core.panel(BOARD[board][0], extra_rev=fm()); G = core.facts(A); _, S = core.scores(A, G)
    for v in S.values(): v[np.ix_(np.array(A["fms"]) >= "2026-02", np.isin(A["codes"], LATE))] = np.nan
    return A, S, core.returns(A)


def pick():
    picks = {}
    for board, (_, y0, c0) in BOARD.items():
        A, S, R = reviewed(board); rets = {v: np.r_[core.book(A, S[v[0]], R, v[1], v[2], last=True)[0][:-1], np.nan] for v in core.VERS}
        _, ch = core.chain(rets, A, y0, c0); picks[board] = {str(y): list(ch[y]) for y in (2026, 2027)}
        y = pd.to_datetime(A["ent"]).year.values; X = np.array([rets[v] for v in core.VERS])
        for Y in (2026, 2027):
            tr = (y < Y) & (y >= y0) & np.isfinite(X).all(0) & (X != 0).any(0); sh = X[:, tr].mean(1) / X[:, tr].std(1, ddof=1) * 12 ** .5; o = np.argsort(-sh)[:5]
            print(board, Y, "months", tr.sum(), "last entry", str(A["ent"][tr][-1])[:10], [("_".join(map(str, core.VERS[i])), round(sh[i], 3)) for i in o])
    out = {"made": "wire_tw_sales.py pick, 2026-12-24: best Sharpe of 27 versions on the months before, on the reviewer's books; 2027 on data to 21 December 2026 "
                   "(the last full month ends at the open of 14 December)", "picks": picks, "late_filers": LATE, "closed": SHUT}
    (CFG / "tw_sales.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def sales_of(first, last):
    R = pd.concat([pd.read_parquet(f"data/rev_{x}.parquet") for x in ("sii", "otc")] + [fm()]).drop_duplicates(["period", "code"])  # MOPS first
    R = R[R.period.between(first, last) & R.code.str.fullmatch(r"[1-9]\d{3}")]; m = [str(p) for p in pd.period_range(first, last, freq="M")]
    alive = R.code[(R.period >= m[-8]) & R.rev.notna()].unique(); R = R[R.code.isin(alive)]
    return tuple(R.pivot(index="period", columns="code", values=c).reindex(m).sort_index(axis=1) for c in ("rev", "rev_py"))


def packed(first, last):
    rev, py = sales_of(first, last); a, b = rev.to_numpy(float), py.to_numpy(float).copy(); none = np.iinfo("int32").min
    b[12:] -= np.where(np.isfinite(a[:-12]), a[:-12], 0); z = lambda x: np.where(np.isfinite(x), x, none).round().astype("int32")
    return dict(months=np.array(rev.index, "U7"), codes=np.array(rev.columns, "U4"), rev=z(a), py=z(b))


def seed():
    f = CFG / "tw_sales.npz"; np.savez_compressed(f, **packed("2024-11", "2026-11")); tw.seed.cache_clear(); rev, py = tw.seed(); a, b = sales_of("2024-11", "2026-11")
    print("seed", rev.shape, f.stat().st_size, "bytes; reads back equal:", np.array_equal(rev, a, equal_nan=True), np.array_equal(py, b, equal_nan=True))


def frames(A, t, ev):
    """The module's inputs for signal month t, from the reviewer's arrays."""
    now = pd.DataFrame(dict(close=A["C"][t], value=A["V"][t], pe=A["pe"][t]), A["codes"]); back = pd.Series(A["C"][t - 6], A["codes"])
    moved = ev[(ev.date > A["sig"][t - 6]) & (ev.date <= A["sig"][t])]; i = A["per"].index(str(pd.Period(A["fms"][t]) - 1))
    return now, back, moved, tuple(pd.DataFrame(A[k][i - 24:i + 1], columns=A["codes"]) for k in ("rev", "py"))


def held_after(A, R, h):
    """Weights at the next open of what the reviewer's book held from open t on."""
    t, ii, w, g = h; w = np.where(R[1][t][ii], 0, w * (1 + g)) / (1 + (w * g).sum()); return {str(A["codes"][i]): float(x) for i, x in zip(ii, w) if x > 1e-9}


def fills(A, t, code):
    j = int(np.searchsorted(A["codes"], code)); q = pd.Series(dict(open=A["O"][t][j], close=A["Ce"][t][j], ref=A["ref"][t][j])); o = pd.Series(dict(open=A["oth"][t][j], close=np.nan))
    return tw.can_trade(q if A["O"][t][j] > 0 else None, o, A["C"][t][j])


def check():
    ev = core.events()
    for board, (_, _, c0) in BOARD.items():
        A, S, R = reviewed(board); first = next(i for i, e in enumerate(A["ent"]) if str(e)[:4] == str(c0)); versions = [("mix", 10, 4), ("mix", 20, 4), ("mix", 40, 2), ("four", 40, 2), ("sue", 20, 1)]
        gap = names = months = top = lim = nl = 0
        books = {v: {h[0]: h for h in core.book(A, S[v[0]], R, v[1], v[2], detail=True, last=True)[2]} for v in versions}
        for t in range(first, A["T"]):
            f = frames(A, t, ev); modern = str(A["ent"][t]) >= "2015-06"
            for v in versions:
                s = tw.score(v[0], *f); s = s.drop([c for c in LATE if c in s.index]) if A["fms"][t] >= "2026-02" else s; ranked = tw.ranking(s)
                want = pd.Series(S[v[0]][t], A["codes"]).dropna(); top += ranked[:v[1] * v[2]] != list(want.sort_values(ascending=False, kind="stable").index)[:v[1] * v[2]]
                gap = max(gap, float((s.dropna() - want).abs().max())); held = held_after(A, R, books[v][t - 1]) if t - 1 in books[v] else {}
                j = {c: int(np.searchsorted(A["codes"], c)) for c in {*held, *ranked[:v[1] * v[2]]}}
                if modern:
                    for c in j: b, z = fills(A, t, c); nl += 1; lim += b != R[2][t][j[c]] or z != R[3][t][j[c]]
                goal = tw.targets(ranked[:v[1] * v[2]], held, v[1], v[2], lambda c: R[2][t][j[c]], lambda c: R[3][t][j[c]])
                _, ii, w, _ = books[v][t]; ref = {str(A["codes"][i]): x for i, x in zip(ii, w)}; months += 1; goal = {c: x for c, x in goal.items() if x > 1e-9}
                if set(goal) != set(ref): names += 1; print("  names differ", board, v, A["fms"][t], set(goal) ^ set(ref))
                else: gap_w[board] = max(gap_w.get(board, 0), max(abs(goal[c] - ref[c]) for c in ref))
        print(f"{board}: {months} month x version, first {A['fms'][first]}; score gap at most {gap:.1e}; rankings that differ {top}; name lists that differ {names}; weight gap at most {gap_w.get(board):.1e}; limit checks {nl}, wrong {lim}", flush=True)


def fixture():
    ev, out = core.events(), {}
    for board, months in (("main", ["2026-05", "2026-07", "2026-08", "2026-10", "2026-12"]), ("tpex", ["2026-05", "2026-07", "2026-08", "2026-10", "2026-12"])):
        A, S, R = reviewed(board); out[f"{board}_codes"] = A["codes"].astype("U4"); live = np.zeros(A["N"], bool)
        for v in (("mix", 10, 4), ("mix", 20, 4), ("mix", 40, 2)):
            H = {h[0]: h for h in core.book(A, S[v[0]], R, v[1], v[2], detail=True, last=True)[2]}
            for m in months:
                t = A["fms"].index(m); _, ii, w, _ = H[t]; k = f"{board}_{m}_{v[1]}_{v[2]}"; held = held_after(A, R, H[t - 1])
                out |= {k + "_names": A["codes"][ii].astype("U4"), k + "_weights": w, k + "_held": np.array(list(held), "U4"), k + "_was": np.array(list(held.values()))}
        for m in months:
            t = A["fms"].index(m); live |= A["V"][t] >= 1e7
            for k, x in dict(close=A["C"][t], value=A["V"][t], pe=A["pe"][t], back=A["C"][t - 6], open=A["O"][t], end=A["Ce"][t], ref=A["ref"][t], other=A["oth"][t]).items(): out[f"{board}_{m}_{k}"] = x.astype("float64")
            e = ev[(ev.date > A["sig"][t - 6]) & (ev.date <= A["ent"][t]) & ev.code.isin(A["codes"])]
            for k in ("code", "kind", "date", "prev", "ref"): out[f"{board}_{m}_moved_{k}"] = e[{"kind": "k"}.get(k, k)].to_numpy(dict(code="U4", kind="U3", date="datetime64[D]").get(k, float))
            out[f"{board}_{m}_days"] = np.array([A["sig"][t], A["ent"][t]], "datetime64[D]")
        for m, v in (("2026-07", ("mix", 10, 4)), ("2026-12", tuple(json.loads((CFG / "tw_sales.json").read_text(encoding="utf-8"))["picks"][board]["2026"]))):  # an account that starts with this month
            t = A["fms"].index(m); late = S[v[0]].copy(); late[:t] = np.nan; ret, _, H = core.book(A, late, R, v[1], v[2], detail=True, last=True); h = next(h for h in H if h[0] == t)
            out |= {f"{board}_{m}_new_names": A["codes"][h[1]].astype("U4"), f"{board}_{m}_new_return": np.array([ret[t]])}
        keep = live | np.isin(A["codes"], np.unique(np.concatenate([out[k] for k in out if k.startswith(board) and k.endswith(("_names", "_held"))])))
        for k in [k for k in out if k.startswith(board) and len(out[k]) == A["N"]]: out[k] = out[k][keep]
        print(board, int(keep.sum()), "of", A["N"], "codes")
    used = np.union1d(out["main_codes"], out["tpex_codes"]); full = sales_of("2024-04", "2026-11"); m = full[0].loc[:"2024-10"].reindex(columns=used)
    z = lambda x: np.where(np.isfinite(x), x, np.iinfo("int32").min).round().astype("int32"); out |= dict(old_months=np.array(m.index, "U7"), old_codes=used.astype("U4"), old_rev=z(m.to_numpy(float)), old_py=z(full[1].loc[:"2024-10"].reindex(columns=used).to_numpy(float)))
    f = ROOT / "tests/fixtures/round20/tw_sales.npz"; np.savez_compressed(f, **out); print("fixture", f.stat().st_size, "bytes")


gap_w = {}
{"pick": pick, "seed": seed, "check": check, "fixture": fixture}[STEP]()
