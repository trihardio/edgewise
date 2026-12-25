"""Pass and drop rules of the nine accounts of round 23, added to pass_drop.csv with the method of pass_drop.py, stops.py and final_table.py. From this folder:

    P=../../../../.venv/bin/python; H="$P ../../../heavy.py"
    $H $P ../wire_idx_recovery.py his FOLDER/recovery.csv       Recovery Leaders without interest on idle rupiah
    $H $P pass_drop_round23.py series FOLDER                    the daily returns of each account as it runs
    $H $P pass_drop_round23.py rows FOLDER                      the 68 old rows made again as a check, then the nine new ones

final_table.py writes the 68 old rows only: run this again after it. No ledger is written."""
import env, io, sys
from pathlib import Path
import numpy as np, pandas as pd
R23 = env.HERE.parent
L = ("31mar27", "30jun27", "31dec27")
# h: what is kept of the mean for hindsight, c: the return a year to expect (Jakarta: in dollars), as the round 23 portfolio lab set them (base23.py, p3.py, p6.py) unless said.
# zero: flat overnight, paid no interest and tested so. Such an account is measured over zero, and no bills are taken off (the lab plans its day half so)
NEW = {
    "crypto-coin-desk": dict(h=.56 * .75 + .44 * .5, c=.185, note="Also needs a Sharpe over 1 and not to be behind 56% Flow Book v2 and 44% Big Money Lean on 30 June 2027 (over 3 points behind drops it)"),  # c: middle of the reviewer's 12 to 25
    "idx-vote-book-band": dict(h=.5, c=.233, note="Also needs a turnover of at most 80% of IDX Vote Book, One Session Sooner, and to be at most 3 points behind it, by 30 June 2027"),
    "idx-neural-six": dict(h=.5, c=.278, note="Also needs a turnover of at most two thirds of Neural Three's, and a fall no deeper, by 31 December 2027"),
    "idx-recovery-all": dict(h=.5, c=.118, note="Waits in cash: also needs two recoveries of the Jakarta market to have been traded, and a result over rupiah bills"),  # c: the lab's 15.7 less the interest
    "us-nasdaq-day-half": dict(h=.6, c=None, zero=True, note="Also needs real fills that cost at most 2 cents a share a side over 60 sessions"),
    "us-nasdaq-day-shares": dict(h=.6, c=.135, note="Also needs to be at most 3 points a year behind the Nasdaq Day Book on 31 December 2027"),  # h: its twin's; c: middle of the card's 12 to 15
    "fx-fix-clock": dict(h=.5, c=.02, zero=True, note="Also needs a measured dollar-yen round trip, spread and commission, of at most 0.015% on 31 March 2027"),  # c: the card
    "us-desk": dict(h=.5, c=None, note="Also needs 200 or more Report Day trades that average over +0.20% after costs by 30 June 2027"),
    "crypto-small-coin-carry-five": dict(h=.6, c=None, note="Also needs to be level with or ahead of Small Coin Carry by 30 June 2027, and over Treasury bills for 2027"),
}


def read(f):
    d = pd.read_csv(f)
    return pd.Series(d.iloc[:, 1].to_numpy(float), pd.DatetimeIndex(pd.to_datetime(d.iloc[:, 0])))


def series(out):
    sys.path[1:1] = [str(R23 / f) for f in ("review_costs_crypto", "review_costs_stocks", "review_nq_shares")]
    S = {"idx-neural-six": read(R23 / "review_costs_stocks/returns_rebuilt_neural_averaged.csv"), "idx-recovery-all": read(out / "recovery.csv"),
         "us-nasdaq-day-half": read(R23 / "review_nq_shares/returns_day_half_on_top_rebuilt.csv"), "fx-fix-clock": read(R23 / "review_wildcard/returns_fix_clock_as_coded.csv"),
         "us-desk": read(R23 / "review_us_desk/returns_us_desk_without_engine_compounding.csv"), "crypto-small-coin-carry-five": read(R23 / "all_versions/returns_small_coin_carry_five.csv")}
    import acct as a  # Vote Book: the reviewer's live form, January's bands, nothing earned on idle rupiah
    W = np.load(a.ME / "data/Wv_refit_1.npy"); band = np.full(a.T, .01)
    for y, (_, b) in a.pick(W, (1,), pre=2)[1].items(): band[a.yr == y] = b
    S["idx-vote-book-band"] = pd.Series(a.acct(W, band, 1, pre=2, rate=0 * a.rf)["ret"][a.i0], a.days[a.i0])
    a.X.clear(); del W
    import rebuild as rb  # Nasdaq shares: the 10,000 dollars of the account, not the 25,000 of the reviewer's file
    S["us-nasdaq-day-shares"] = rb.run(10_000, Q=rb.GQ, S=rb.GS).ret
    import lib23 as v  # Coin Desk: the gap fixed at 0.05, memecoins at 0.15% a side. The interest on the bills is added in rows()
    lean = ((v.W0["BG"] + v.W0["Gx"]) / 2).astype(float)
    S["crypto-coin-desk"] = v.acct(.56 * v.ban(v.flow(), v.bad) + .44 * v.ban(lean, v.bad), "gap", .05, v.CLOW, start="2024-07-01", end="2026-12-22").ret
    pd.DataFrame({k: s.set_axis(pd.DatetimeIndex(s.index).tz_localize(None).normalize().as_unit("ns")) for k, s in S.items()}).to_parquet(out / "series.parquet")


def status():
    """Tier, venue, stop, ledger and tested figures of the new accounts, from their modules (reads files only)."""
    from lemma.forwardtest import bot, coin_desk, fix_clock, idx_neural_six, idx_recovery, idx_vote_band, nq_day_shares, round23, us_desk
    from lemma.forwardtest import small_coin_carry_five as five
    def no(*a, **k): raise RuntimeError("no ledger is written here")
    bot._write = no
    file = {m.RULE: m.FILE for m in (coin_desk, five)} | {b.rule: b.file for b in (*(m.BOOK for m in (fix_clock, idx_neural_six, idx_recovery, idx_vote_band, us_desk)), nq_day_shares.DAY, nq_day_shares.WHOLE)}
    S = {s["rule"]: s for s in (*round23.status("crypto"), *round23.status("idx"), five.status())}
    return {k: dict(tier=S[k]["tier"], venue=S[k]["venue"], halt=float(S[k]["halt_pct"]), ledger=Path(file[k]).stem, tested=S[k]["tested"]) for k in NEW}


def table(B, u, ledger, T, stop, hit, note, credit):
    """The rows of final_table.py from what prepare() of pass_drop.py gives. credit: interest an account is paid with or without an edge."""
    import groups_of, pass_drop as p
    rows, r2 = [], lambda x: round(round(x, 2), 1)  # rounded twice, as the lab's two files do
    for k, b in B.items():
        i = credit.get(k, 0.0); a, z = p.world(b["x"], u, b["plan"] + i), p.world(b["x"], u, i)
        e, q = [np.quantile(a[:, j], p.END_Q[j]) for j in range(3)], [np.quantile(z[:, j], p.KEEP_Q[j]) for j in range(3)]
        if e[2] > q[2]: e[2] = q[2] = (e[2] + q[2]) / 2
        jz, ja = p.judge(z, e, q), p.judge(a, e, q); us = T[k]["venue"] == "us"; beta = round(b["beta"], 2)
        m = f" minus {beta:.2f} x {p.MARKET[T[k]['venue']]}" + (" and bills on the rest" if us else "") if beta else " minus bills" if us else ""
        pk, nk = round(100 * (ja == 1).mean(), 2), round(100 * (jz == 1).mean(), 2); know = (2.93 * b["vol"] / b["plan"]) ** 2 if b["plan"] > 0 else np.inf
        rows.append(dict(account=k, ledger=ledger[k], tier=T[k]["tier"], measure="account result" + m, planned_return_pct_a_year=r2(100 * (b["plan"] + i)), tested_return_pct_a_year=r2(100 * (b["tested"] + i)), swings_pct_a_year=r2(100 * b["vol"]),
            ends_at_once_fall_pct=stop[k], that_fall_ends_a_sound_book_pct=hit[k], **{f"ends_{d}": r2(100 * x) for d, x in zip(L, e)}, **{f"keeps_{d}": r2(100 * x) for d, x in zip(L, q)}, date_of_check="2027-03-31, 2027-06-30, last 2027-12-31",
            no_edge_passes_pct=r2(nk), no_edge_ended_pct=r2(100 * (jz == -1).mean()), planned_passes_pct=r2(pk), planned_wrongly_ended_pct=r2(100 * (ja == -1).mean()), kept_and_real_pct=round(100 * pk / (pk + nk), 0),
            years_alone_to_know=r2(min(know, 999)), judged_with=groups_of.of(k), note=note.get(k, "")))
    return pd.DataFrame(rows)


def rows(out):
    import accounts as ac, pass_drop as p
    csv = env.HERE / "pass_drop.csv"; old = b"".join(csv.read_bytes().splitlines(keepends=True)[:69]); O = pd.read_csv(io.BytesIO(old), keep_default_na=False).set_index("account")
    assert len(O) == 68 and not set(O.index) & set(NEW)
    u = p.block_days(np.random.default_rng(23))
    again = table(p.prepare(), u, O.ledger, p.T, O.ends_at_once_fall_pct, O.that_fall_ends_a_sound_book_pct, O.note, {}).set_index("account")
    num = [c for c in O if pd.api.types.is_numeric_dtype(O[c])]; far = (again[num] - O[num]).abs(); word = [c for c in O if c not in num]
    print("the 68 old rows made again: largest difference", round(float(far.max().max()), 3), "| words alike", bool((again[word] == O[word]).all().all()), "| over 0.11:", list(far.index[(far > .11).any(axis=1)]))

    X = pd.read_parquet(out / "series.parquet"); R = {k: X[k].dropna() for k in NEW}; T = status(); D = {}
    sys.path.append(str(env.HERE.parents[1] / "round22/portfolio"))
    from mix22 import ALL, PL, WHEN, day, fx, plan
    f = fx().pct_change()
    for k, v in NEW.items():
        s = day(R[k].reset_index()); D[k] = (1 + s) * (1 + f.reindex(s.index).fillna(0)) - 1 if T[k]["venue"] == "idx" else s
        ALL[k] = (None, None, 0, v["h"], None, 0, v["c"]); PL[k] = {"crypto": "cr", "idx": "id", "us": "us"}[T[k]["venue"]]; WHEN[k] = "now"
    P = plan(pd.DataFrame(D), list(NEW))
    for k, v in NEW.items():
        t = T[k]; y = ac.stats(R[k]); q = t["tested"]
        print(f"{k}: tested {q['year_pct']} / {q['sharpe']} / {q['max_drawdown_pct']}, series {y[0]:.1f} / {y[1]:.2f} / {y[2]:.1f}, {R[k].index[0].date()} to {R[k].index[-1].date()}, {t['venue']}, stop {t['halt']}")
        if v.get("zero"): P.loc[k, "a"] = P["mean"][k] * P.years[k] / (P.years[k] + 2) * v["h"]; t["venue"] = "zero"
    print(P[["years", "mean", "vol", "a", "b", "c", "plan"]].astype(float).round(4).to_string())
    ledger = {k: T[k]["ledger"] for k in NEW}; p.MARKET["zero"] = "SPY"
    p.books, p.T, ac.A, ac.load = P, T, {k: (ledger[k], None, k) for k in NEW}, lambda: {k: r[r.ne(0).cummax()].astype(float) for k, r in R.items()}
    B = p.prepare(); credit = {"crypto-coin-desk": .5 * float(p.IRX.iloc[-1]) * 365.25}; print("interest on the half in bills, % a year:", round(100 * credit["crypto-coin-desk"], 2))
    w, hit = p.block_days(np.random.default_rng(5))[:3000], {}
    for k, r in ac.load().items():  # as stops.py
        r = r[(r.index >= "2016") & (r.index <= "2026-12-21")].asfreq("D").fillna(0).to_numpy()[-p.HIST:]
        q = np.log1p(np.clip(r - r.mean() + (B[k]["plan"] + credit.get(k, 0)) / 365.25, -.95, None))[::-1]; e = np.cumsum(q[w % len(q)], axis=1); e = np.c_[np.zeros(len(e)), e]
        hit[k] = round(100 * (1 - np.exp((e - np.maximum.accumulate(e, axis=1)).min(axis=1)) >= T[k]["halt"] / 100).mean(), 1)
    n = table(B, u, ledger, T, {k: T[k]["halt"] for k in NEW}, hit, {k: v["note"] for k, v in NEW.items()}, credit)
    assert list(n.columns) == ["account", *O.columns] and (n.ends_31mar27 < n.keeps_31mar27).all() and (n.ends_31dec27 <= n.keeps_31dec27 + .11).all()
    print({k: (round(b["corr"], 2), round(b["beta"], 2), round(b["cut"], 2)) for k, b in B.items()}); print(n.drop(columns=["note", "date_of_check", "judged_with"]).T.to_string())
    csv.write_bytes(old + n.to_csv(index=False, header=False, lineterminator="\n").encode())


if __name__ == "__main__":
    {"series": series, "rows": rows}[sys.argv[1]](Path(sys.argv[2]))
