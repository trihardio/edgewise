"""Step 4: the three accounts, old and new, green days, files. Memecoins at 1% a side (0.15% beside it)."""
import json; from base23 import *
OLD = ["f_old", "l_old", "v_old", "t_old", "engineA", "fd_old"]; NEW = ["f_net", "l_net", "v_new", "t_new", "engineA", "desk_new"]; SMALL = NEW[:5] + ["fd_new"]; out, rows, green = {}, [], []; fx = M.fx(); CASHLESS = {}
for low in (0, 1):
    W = world(low)
    for a, (cap, fc, fu) in ACC.items():
        kb = None
        for name, menu, day, read, keep in (("round 22 as published", M.N6, 0, "old", 1.), ("six as they run", OLD, 0, "old", 1.), ("new, round 22 reading, no bills", NEW, 1, "old", 1.), ("NEW: netted, bills", NEW, 1, "net", KEEP[a]), ("new, small companies only", SMALL, 1, "net", KEEP[a]), ("new, small companies only, round 22 reading", SMALL, 1, "old", 1.)):
            if low and name.startswith("round 22"): continue
            V = put_day(*W, menu, cap, fc, fu) if day else W; mn = menu + (["dayh"] if day else []); r = row(V, name, mn, cap, fc, fu, read, keep, N=5000, green=True); w, m = r["w"], r["m"]; g = {}
            if name == "six as they run": b = r
            elif not name.startswith("round 22"): g = gain(r["x"], b["x"]) | dict(add=add(r, b)[0], add2=float(add(r, b, True)))
            rows.append(dict(account=a, memecoins=".15%" if low else "1%", cut=STATE["cut"] if day else 0) | {k: v for k, v in r.items() if k not in ("x", "x2", "w", "m", "f", "q")} | g)
            for lab, z in ((name, r["x"]), (name + ", 2x costs", r["x2"])): green.append(dict(account=a, memecoins=".15%" if low else "1%", version=lab, **{k: summ(z)[k] for k in ("yr", "sr", "dd", "wm", "exbest")}, **colours(z)))
            if name.startswith("NEW") and not low:
                r["x"].rename("ret").rename_axis("date").to_csv(HERE / f"returns_{a}.csv", float_format="%.8f"); rp = (1 + r["x"]) * (1 + (1 / fx).pct_change().reindex(r["x"].index).fillna(0)) - 1; R = V[0]
                for y in (2022, 2024, 2026): Z = R.copy(); Z.loc[f"{y}-01-01":] = 9.; assert np.allclose(M.alloc(R, y, mn, cap, fc, fu)[0], M.alloc(Z, y, mn, cap, fc, fu)[0])          # January weights do not see later data
                h = forward(V[3], V[2], w, m, fu, "half", N=8000, keep=keep, bill=.036, shock=SHOCK * fc, up=UP * fc)
                out[a] = dict(money=dict(coins=round(m["cr"], 3), idx=round(m["id"], 3), us=round(m["us"], 3)), units={k: round(float(v), 4) for k, v in w.items()}, coin_size=fc, us_size=fu, kept_on_exchanges=keep, total=round(float(w.drop("dayh").sum()), 2), rupiah_a_year=summ(rp)["yr"], if_rupiah_falls_20=round(-20 * m["id"], 1), half_the_edge=dict(yr=float(h["yr"]), bad=float(h["dd_bad"]), half=float(h["half"])), monthly_paid=summ(M.monthly(R, NEW, cap, fc, fu))["yr"], free=summ(chain(R, NEW, cap, fc, fu))["yr"], crash_loss=round(float(100 * np.mean(SHOCK) * fc * m["cr"]), 1), crash_loss_added=round(float(100 * (.274) * fc * m["cr"]), 1), margin_most=round(float(used(w, m, "desk_new")["2022":].max()), 2), day_half_cut=STATE["cut"], smallest_vote_usd=round(1e8 * float(fx.iloc[-1]) / w["v_new"]))
            OVER.clear()
        print(low, a, "done", flush=True)
t = pd.DataFrame(rows); t.to_csv(HERE / "accounts.csv", index=False); pd.DataFrame(green).to_csv(HERE / "green.csv", index=False); json.dump(out, open(HERE / "accounts.json", "w"), indent=1); print(json.dumps(out))
