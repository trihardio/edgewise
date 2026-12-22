"""The live module against the lab's own code and saved targets: python wiring_ml/parity.py [fixture]. Needs train.py 2027Q1's data folder."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel_ext import *  # noqa: E402,F403
from build_wide import build  # noqa: E402

short = lambda d: d.set_axis([c.split(":")[1] for c in d], axis=1)  # noqa: E731
P = Ext(pd.Timestamp("2026-12-22", tz="UTC"))
S = X.spot("full", P.idx, pd.Index(P.cols))
RAW = {"high": P.h, "low": P.l, "close": P.c, "qv": P.qv, "taker": P.taker, "fund": P.fund, "age": P.age, "s_close": S["close"], "s_qv": S["qv"], "s_tb": S["tbq"]}
RAW = {k: short(v) for k, v in (RAW | {k: P.fact("qv" if k == "hqv" else k) for k in live.SUMS}).items()}


def inputs(day):
    """What the live job reads on the morning after `day`: the coins with a bar in its window, the days it asks for."""
    i = P.idx.get_loc(pd.Timestamp(day, tz="UTC")); on = RAW["close"].columns[RAW["close"].iloc[i - live.DAYS + 1:i + 1].notna().any()]; out = {}
    for k, v in RAW.items():
        n = live.HOURS if k in live.SUMS or k == "fund" or k[:2] == "s_" else live.DAYS
        out[k] = v[on].iloc[i - live.DAYS + 1:i + 1].copy()
        out[k].iloc[:-n] = np.nan
    return out


def main():
    cfg, _ = live.fixed(); W = build(P); W["sym"] = [c.split(":")[1] for c in np.array(P.cols)[W.s]]
    for day in ("2021-08-10", "2022-06-15", "2023-03-10", "2024-08-05", "2025-10-10", "2026-05-20", "2026-12-21"):
        r = live.rows(inputs(day), cfg["facts"], cfg["levels"])[-1]; w = W[W.d == P.idx.get_loc(r["day"])].set_index("sym").reindex(r["coins"])
        a, b = np.concatenate([r["X"], r["levels"]], 1), w[cfg["facts"] + cfg["levels"]].to_numpy(np.float32); gap = np.abs(a - b)[:, :58]
        lv = np.nanmax(np.abs(a - b)[:, 58:] / (np.nanstd(W[cfg["levels"]].to_numpy(), 0)), 0)
        print(day, "coins", len(r["coins"]), "lab", (W.d == P.idx.get_loc(r["day"])).sum(), f"ranks: largest gap {np.nanmax(gap):.4f}, cells off by over 0.001: {np.nanmean(gap > 1e-3):.2%}; levels: largest gap {lv.max():.1e} standard deviations ({cfg['levels'][lv.argmax()]}); missing in one only {(np.isnan(a) != np.isnan(b)).sum()}", flush=True)
    T = {}
    for p in DATA.glob("T_*_*_*.pkl"): T |= {f"{p.stem[2:]}_{k}": v for k, v in pd.read_pickle(p).items()}
    T |= pd.read_pickle(DATA / "T_picker.pkl"); saved = pd.read_parquet("data/T_choose.parquet"); picks = cfg["picks"].copy()
    for year in ("2026", "2027"):
        cfg["picks"]["2026"] = picks[year]
        lab = {b: short(sum(T[c].astype(float) for c in picks[year][b]) / len(picks[year][b])) for b in (live.BOOK, live.PICKER)}; lab[live.BOOK] /= cfg["gross"]
        if year == "2026": print("ML book, the lab's saved T_choose against its code rerun here, 2026-11-20:", float((short(saved).loc["2026-11-20"] / cfg["gross"] - lab[live.BOOK].loc["2026-11-20"]).abs().max()))
        for day in ("2026-11-05", "2026-11-20", "2026-12-04", "2026-12-15", "2026-12-21"):
            got = live.books(inputs(day))
            for b, w in got.items():
                x = lab[b].loc[day]; x = x.where(RAW["close"].loc[day].notna(), 0.0); g = w.reindex(x.index, fill_value=0.0); d = (g - x).abs()
                print(f"versions of {year}, {day} {b}: coins {len(w)} lab {(x.abs() > 1e-9).sum()}, gross {w.abs().sum():.4f} lab {x.abs().sum():.4f}, largest gap {d.max():.1e} ({d.idxmax()}), sum of gaps {d.sum():.1e}", flush=True)


def fixture():
    """Real inputs of 40 coins with the lab's raw facts, and one day's facts of every coin with the lab's own weights before the holding period."""
    import feats, rff, pick2
    from sdf import chain
    from menu import LAM, slice_, wide_cols
    day = pd.Timestamp("2026-11-20", tz="UTC"); i = P.idx.get_loc(day); D = inputs("2026-11-20"); cfg, _ = live.fixed(); z = {}
    top = D["qv"].iloc[-30:].median().where(D["s_qv"].iloc[-1].notna()).nlargest(36).index
    few = sorted({*top, *[c for c in D["close"] if D["close"][c].iloc[-1] > 0 and not D["s_qv"][c].iloc[-1] > 0 and D["prem"][c].iloc[-1] < 9][:4]}); z["coins"] = np.array(few)
    z |= {f"D:{k}": v[few].iloc[-(live.HOURS if k in live.SUMS or k == "fund" or k[:2] == "s_" else live.DAYS):].to_numpy(np.float32) for k, v in D.items()}
    F = feats.facts(P); z["facts"] = np.stack([short(F[k].replace([np.inf, -np.inf], np.nan)).loc[day, few].to_numpy() for k in cfg["facts"]], 1); del F
    r = live.rows(D, cfg["facts"], cfg["levels"])[-1]; z |= {f"row:{k}": np.array(r[k], dtype=str if k == "coins" else np.float32) for k in ("coins", "X", "levels", "rank", "vol")}
    W = build(P); W = W[W.d <= i + 1]; cols = wide_cols(W); rff.hold = lambda w, H: w; cells = ["0_150_14_rff10", "0_150_14_rff100", "0_150_14_ridge3", "60_200_28_soft2", "60_200_28_rff10"]; got = {}
    for lo, hi, H in ((0, 150, 14), (60, 200, 28)):
        L = slice_(W[[*cols, *META]], lo, hi, cols); a = {f"rff{x:.0f}": t for x, t in rff.Rff(P, L, cols, H, 3000, seed=7, top=9999).fit(LAM, start="2026-10-01").items()}
        a |= chain(rff.Rff(P, L, cols, H, 0, top=9999), ["soft2", "ridge3"], cols, start="2026-10-01", smooth=False)[0]; got |= {f"{lo}_{hi}_{H}_{k}": short(t).loc[day] for k, t in a.items()}
    z["mix_cells"], z["mix"] = np.array(cells), np.stack([got[c].reindex(r["coins"]).fillna(0).to_numpy() for c in cells])
    cells = cfg["picks"]["2026"][live.PICKER]; z["pick_cells"] = np.array(cells); lab = [short(pick2.base("_".join(c.split("_")[:2]), int(c.split("_")[2]), 1)).loc[day] for c in cells]
    z["pick"] = np.stack([x.reindex(r["coins"]).to_numpy(np.float32) for x in lab]); out = ROOT / "tests/fixtures/round19/ml_crypto.npz"; np.savez_compressed(out, **z); print(out, out.stat().st_size, "coins", len(few), len(r["coins"]))


if __name__ == "__main__":
    fixture() if sys.argv[1:] == ["fixture"] else main()
