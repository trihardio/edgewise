"""Menu hindsight: let January choose the books by their own past only, from every reviewed book, dead weight included."""
import base; from base import *
X = dict(unlock=("review_shorts/returns_unlock_short_review.csv", "cr"), rotcore=("review_trend/returns_rotation_plus_core_rebuilt.csv", "cr"), bounce=("review_rescue_crypto/returns_failed_bounce_corrected.csv", "cr"),
         mlbook=("review_ml_crypto/corrected_ml_book_choice_from_all_models.csv", "cr"), picker=("review_ml_crypto/rebuilt_picker_chooser_with_december.csv", "cr"), venue=("review_events/returns_venue_fade_corrected.csv", "cr"),
         cascade=("review_events/returns_cascade_rebuilt.csv", "cr"), volopt=("review_options/returns_vol_regime_corrected.csv", "cr"), rescue=("review_rescue_stocks/returns_rescue_splice.csv", "id"), idxevent=("events/returns_idx_event_book.csv", "id"),
         lockup=("us_factory/returns_lockup_fade.csv", "us"), insider=("review_us_factory/returns_insider_scorecard_corrected.csv", "us"))
raw = pd.read_csv
def rd(p):
    d = raw(p); d.columns = ["date"] + list(d.columns[1:]); d["date"] = pd.to_datetime(d.date, utc=True).dt.normalize(); return d.groupby("date", as_index=False).ret.apply(lambda v: (1 + v).prod() - 1)
base.pd.read_csv = lambda p, **k: raw(p, **k) if k or "ecb" in str(p) else rd(p)
for n, (f, p) in X.items(): F[n] = f; PLACE[n] = p
R = panel(); base.pd.read_csv = raw
print({n: (str(R[n].first_valid_index().date()), st(R[n]["2022":END].fillna(0))["yr"]) for n in X})
ALL = [n for n in R]
def pick(k, score):
    """k books a place, best past score; needs a year of history."""
    def fn(R_, y, menu, size, cap, risk):
        h = R_[:f"{y-1}-12-31"]; ok = [n for n in ALL if h[n].notna().sum() >= 364]; s = {n: h[n].dropna() for n in ok}
        s = pd.Series({n: (v.mean() / v.std() if score == "sr" else v.mean()) for n, v in s.items()}); s = s[s > 0]
        ch = [n for p in ("cr", "id", "us") for n in s[[i for i in s.index if PLACE[i] == p]].nlargest(k[p]).index]; LOG[y] = ch; return alloc(R_, y, ch, size, cap, risk)
    return fn
for a, k in (("steady", dict(cr=2, id=3, us=2)), ("aggressive", dict(cr=2, id=3, us=2)), ("moonshot", dict(cr=2, id=3, us=1))):
    menu, f, cap = ACC[a]
    for sc in ("sr", "mean"): LOG = {}; x, _ = run(R, menu, f, cap, alloc_fn=pick(k, sc)); m = more(x); print(a, "January picks the books by past", sc, " ".join(f"{i} {v}" for i, v in m.items())); 
    print("   last log", LOG)
rng = np.random.default_rng(1); pool = {p: [n for n in ALL if PLACE[n] == p and n not in ("flow1", "listing1", "mlbook")] for p in ("cr", "id", "us")}
early = [n for n in ALL if R[n][:"2021-12-31"].notna().sum() >= 364 or n in OLD]; pool = {p: [n for n in v if n in early] for p, v in pool.items()}; print("pool", {p: len(v) for p, v in pool.items()}, pool)
for a, k in (("aggressive", dict(cr=2, id=3, us=2)), ("moonshot", dict(cr=2, id=3, us=1))):
    z = [st(run(R, [n for p in k for n in rng.choice(pool[p], k[p], replace=False)], ACC[a][1], ACC[a][2])[0]) for _ in range(300)]; y, s = (np.array([d[q] for d in z]) for q in ("yr", "sr"))
    b = st(run(R, *ACC[a])[0]); print(a, "random menus yr 5/50/95", np.percentile(y, [5, 50, 95]).round(1), "Sharpe", np.percentile(s, [5, 50, 95]).round(2), "| lab menu beats %.0f%% on return, %.0f%% on Sharpe" % (100 * (y < b["yr"]).mean(), 100 * (s < b["sr"]).mean()))
