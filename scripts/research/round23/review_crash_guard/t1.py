"""Tested account with and without the rule, day by day: the crypto pot has two exchange balances and a bills pot at the broker, topped up when a balance leaves its band. Real bill rates (3-month, two days late) beside the lab's flat 3.6%."""
import sys; sys.path.insert(0, "scripts/research/round22/review_portfolio"); from own import *
import glob
O = Path("scripts/research/round23/review_crash_guard"); R, X2 = panel(), panel(True); cap = ACC["aggressive"][0]
s = pd.read_csv(O / "data/shock.csv", parse_dates=["day"]); gr = s[s.book == "live"].set_index("day").gross
f = [p for p in glob.glob("scripts/research/round*/**/*DTB3*", recursive=True) + glob.glob("data/**/*DTB3*", recursive=True)]; print("bill files", len(f)); bill = None
if f:
    d = pd.read_parquet(f[0]) if f[0].endswith("parquet") else pd.read_csv(f[0]); d = d.reset_index() if "DATE" not in "".join(map(str, d.columns)).upper() else d; c = [k for k in d.columns if "DATE" in str(k).upper()] or [d.columns[0]]; v = [k for k in d.columns if k not in c][-1]; bill = pd.Series(pd.to_numeric(d[v], errors="coerce").to_numpy() / 100, pd.to_datetime(d[c[0]])).dropna(); bill = bill[~bill.index.duplicated()].reindex(pd.date_range("2021-06-01", "2026-12-23")).ffill().shift(2); print("bill rate by year", bill.groupby(bill.index.year).mean().round(4).to_dict())
def go(P, fc, rule, rate=.036, lag=3, band=.25, fee=.001, flat=0., acct=1e5, share=.5):
    total, out, moves, low, prev, room = 1., [], 0, 9., None, 9.
    for y in range(2022, 2027):
        w, m = weights(R, y, SIX, cap, fc, 1.); r = P.loc[f"{y}-01-01":min(pd.Timestamp(f"{y}-12-31"), END), w.index].fillna(0.); t = np.full(len(r), 1 - m.sum())
        for p in m.index[m > 0]:
            b = [n for n in w.index if PLACE[n] == p]; u = w[b].to_numpy() / m[p]; x = r[b].to_numpy() @ u
            if p != "cr" or not rule: t = t + m[p] * np.cumprod(1 + x); continue
            pot = 1.; ex = share; due = []; e = []
            for i, day in enumerate(r.index):
                for a in [a for a in due if a[0] <= i]: ex += a[1]; due.remove(a)
                q = rate if np.isscalar(rate) else float(rate.get(day, .036)); g = pot * x[i]; off = pot - ex; ex += g; pot += g + max(off, 0) * q / 365; low = min(low, ex / pot); room = min(room, (ex - .03 * fc * gr.get(day, 1.) * pot) / pot); want = share * pot; v = want - ex - sum(a[1] for a in due)
                if abs(v) > band * want:
                    c = fee * abs(v) + 2 * flat / (acct * m["cr"]); pot -= c; moves += 1
                    if v > 0: due.append((i + lag, v))
                    else: ex += v
                e.append(pot)
            t = t + m[p] * np.array(e)
        if prev is not None: t = t * (1 - sum(abs(m[p] - prev[p]) * FEE[p] for p in m.index))
        prev = m; out.append(pd.Series(total * t, r.index)); total = out[-1].iloc[-1]
    e = pd.concat(out); return e / e.shift(1).fillna(1.) - 1, moves / (len(e) / 365), low, room
for fc in (1., 2., 2.5):
    a, *_ = go(R, fc, False); r, mv, low, room = go(R, fc, True); a2, r2 = go(X2, fc, False)[0], go(X2, fc, True)[0]; print(f"\n{fc}x today {stats(a)}\n   rule {stats(r)}\n   double costs {stats(a2)['yr']} to {stats(r2)['yr']}, {stats(r2)['years']} | moves a year {mv:.1f}, lowest share on the exchange {low:.2f}, least room over 3% upkeep {room:.2f}"); z = green(r); print("   green", {k: z[k] for k in ("day", "week", "month", "worst", "on")})
    if bill is not None: print("   with real bill rates", stats(go(R, fc, True, rate=bill)[0])["yr"])
    print("   $25 a transfer on $50,000", stats(go(R, fc, True, flat=25, acct=5e4)[0])["yr"], "| no interest", stats(go(R, fc, True, rate=0.)[0])["yr"])
    r.rename("ret").rename_axis("date").to_csv(O / f"returns_half_off_{fc:g}x_rebuilt.csv", float_format="%.8f"); l = csv(RS / f"round23/crash_guard/returns_half_off_{fc:g}x.csv"); print("   against the lab's file: corr", round(r.corr(l), 5), "largest daily gap", f"{(r-l).abs().max():.1e}")
r, mv, low, room = go(R, 2., True, share=.6); r2 = go(X2, 2., True, share=.6)[0]; print("\nREPAIRED 2x, 60% on the exchanges", stats(r), "double costs", stats(r2)["yr"], stats(r2)["years"], f"moves {mv:.1f} a year, lowest share {low:.2f}"); r.rename("ret").rename_axis("date").to_csv(O / "returns_60pct_on_2x_corrected.csv", float_format="%.8f")
