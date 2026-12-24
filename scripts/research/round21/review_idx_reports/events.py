"""Own event table from the raw XBRL facts and the exchange's list: one row a report (last upload), dated by that upload. -> data/ev.parquet"""
import glob, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
W = __import__("pathlib").Path(__file__).resolve().parent; RES = W.parents[1]; LAB = W.parent / "idx_reports/data"
T = dict(ni="ProfitLossAttributableToParentEntity", pre="ProfitLossBeforeIncomeTax", rev="SalesAndRevenue", gross="GrossProfit", ocf="NetCashFlowsReceivedFromUsedInOperatingActivities", ga="GeneralAndAdministrativeExpenses",
         cap="PaymentsForAcquisitionOfPropertyPlantAndEquipment", fin="NetCashFlowsReceivedFromUsedInFinancingActivities", ci="ComprehensiveIncomeAttributableToParentEntity", cust="ReceiptsFromCustomers", eps="BasicEarningsLossPerShareFromContinuingOperations",
         ta="Assets", tl="Liabilities", eqy="EquityAttributableToEquityOwnersOfParentEntity", ca="CurrentAssets", cl="CurrentLiabilities", ar="TradeReceivablesThirdParties", inv="CurrentInventories", cash="CashAndCashEquivalents", ccy="DescriptionOfPresentationCurrency", fxr="ConversionRateAtReportingDateIfPresentationCurrencyIsOtherThanRupiah", aud="TypeOfReportOnFinancialStatements")
FL = ["ni", "pre", "rev", "gross", "ocf", "ga", "cap", "fin", "ci", "cust"]
inv = {v: k for k, v in T.items()}; out = []
for f in sorted(glob.glob(str(LAB / "facts/*.parquet"))):
    x = pd.read_parquet(f, filters=[("tag", "in", list(inv))]).astype({"tag": str, "ctx": str, "code": str, "per": str, "year": int}); out.append(x)
x = pd.concat(out); x = x[x.ctx.isin(["CurrentYearDuration", "PriorYearDuration", "CurrentYearInstant", "PriorEndYearInstant"])]
x["k"] = x.tag.map(inv) + x.ctx.map({"CurrentYearDuration": "", "PriorYearDuration": "_y1", "CurrentYearInstant": "", "PriorEndYearInstant": "_ye"})
w = x.drop_duplicates(["code", "year", "per", "k"], keep="last").pivot(index=["code", "year", "per"], columns="k", values="val"); w.columns.name = None; w = w.reset_index()
for c in w.columns[3:]:
    if c not in ("ccy", "aud"): w[c] = pd.to_numeric(w[c], errors="coerce")
l = pd.read_parquet(LAB / "list.parquet"); l = l[l.name.str.lower() == "instance.zip"].groupby(["code", "year", "per"], as_index=False).agg(time=("time", "max"), n=("time", "size"))
w = w.merge(l, on=["code", "year", "per"]); w["p"] = w.per.map({"tw1": 1, "tw2": 2, "tw3": 3, "audit": 4}); w["q"] = w.year * 4 + w.p - 1; w = w.sort_values(["code", "q"]).reset_index(drop=True)
pos = {k: i for i, k in enumerate(zip(w.code, w.q))}


def ago(n):
    """Row of the report n quarters back, only when its file was already up."""
    i = np.array([pos.get((c, q - n), -1) for c, q in zip(w.code, w.q)]); i[(i >= 0) & (w.time.to_numpy()[i] > w.time.to_numpy())] = -1; return i


def at(s, i): a = np.asarray(s, float); return np.where(i >= 0, a[i], np.nan)


i1 = ago(1); same = (i1 >= 0) & (w.ccy.astype(str).to_numpy()[i1] == w.ccy.astype(str).to_numpy()); d = lambda a, b: (a - b) / (np.abs(a) + np.abs(b)); F = {}
for k in FL:
    for s in ("", "_y1"):
        v = w[k + s].fillna(0) if k in ("cap", "fin") else w[k + s]; w["Q" + k + s] = np.where(w.p == 1, v, np.where(same, v - at(v, i1), np.nan))
TA = w.ta.where(w.ta > 0); EQ = w.eqy.where(w.eqy > 0)
for k in ("ni", "pre", "rev", "gross", "ocf", "ga", "ci", "cust"): F["g_" + k] = d(w["Q" + k], w["Q" + k + "_y1"])
F["gy_ni"] = d(w.ni, w.ni_y1); F["gy_rev"] = d(w.rev, w.rev_y1); w["dni"] = w.Qni - w.Qni_y1; F["dni_ta"] = w.dni / TA; F["dni_eq"] = w.dni / EQ; F["docf_ta"] = (w.Qocf - w.Qocf_y1) / TA; F["dpre_ta"] = (w.Qpre - w.Qpre_y1) / TA
R0 = w.Qrev.where(w.Qrev > 0); R1 = w.Qrev_y1.where(w.Qrev_y1 > 0)
for k in ("gross", "pre", "ni", "ga"): F["m_" + k] = (w["Q" + k] / R0).clip(-2, 2); F["dm_" + k] = (w["Q" + k] / R0 - w["Q" + k + "_y1"] / R1).clip(-1, 1)
F["roe"] = w.Qni / EQ; F["roa"] = w.Qni / TA; F["roe_y"] = w.ni / w.p / EQ; F["ocf_ta"] = w.Qocf / TA; F["accr"] = (w.ocf - w.ni) / TA; F["fcf"] = (w.ocf - w.cap.fillna(0)) / TA; F["fin_ta"] = w.Qfin / TA
F["lev"] = w.tl / TA; F["dlev"] = w.tl / TA - w.tl_ye / w.ta_ye; F["cr"] = (w.ca / w.cl.where(w.cl > 0)).clip(0, 20); F["cash_ta"] = w.cash / TA; F["dcash"] = (w.cash - w.cash_ye) / TA; F["dar"] = (w.ar - w.ar_ye) / TA; F["dinv"] = (w.inv - w.inv_ye) / TA; F["dta"] = w.ta / w.ta_ye - 1; F["deq"] = (w.eqy - w.eqy_ye) / TA
g1 = np.asarray(F["g_ni"]); F["g_ni_l1"] = at(g1, i1); F["accel"] = g1 - at(g1, i1); F["seq"] = d(w.Qni, at(w.Qni, i1)); F["turn"] = np.where(np.isfinite(w.Qni) & np.isfinite(w.Qni_y1), ((w.Qni > 0) & (w.Qni_y1 <= 0)).astype(float), np.nan)
Q = [at(w.Qni, ago(n)) if n else np.asarray(w.Qni) for n in range(4)]; ttm = sum(Q); D = np.array([at(w.dni, ago(n)) for n in range(1, 9)]); F["sue"] = np.where(np.isfinite(D).sum(0) >= 3, w.dni / np.nanstd(D, axis=0), np.nan); F["pos4"] = sum((np.nan_to_num(a, nan=0) > 0).astype(float) for a in Q)
pe = pd.to_datetime(w.year.astype(str) + w.p.map({1: "-03-31", 2: "-06-30", 3: "-09-30", 4: "-12-31"})); w["late"] = (w.time - pe).dt.total_seconds() / 86400; F["late"] = w.late; F["dlate"] = w.late - at(w.late, ago(4)); F["audited"] = w.aud.fillna("").str.contains("Audit|Limited").astype(float)
# prices
z = np.load(RES / "round19/ml_idx/data/px.npz"); ix = pd.DatetimeIndex(z["idx"]); a0 = ix.searchsorted(pd.Timestamp("2017-06-01")); P = {k: z[k][a0:] for k in ("O", "Cf", "H", "R", "v20", "tick", "ara", "nosell", "tr")}; ix = ix[a0:]; J = {c[4:]: j for j, c in enumerate(z["cols"])}
w["j"] = w.code.map(J); ok = w.j.notna(); print("reports", len(w), "no price column", int((~ok).sum()), sorted(w.code[~ok].unique())[:40])
fr = pd.DataFrame(F, index=w.index).replace([np.inf, -np.inf], np.nan).astype("float32"); fu = list(fr.columns); w = pd.concat([w[["code", "year", "per", "q", "time", "n", "late", "eps", "ni", "ccy", "fxr", "Qni", "dni", "eqy", "j"]], fr.drop(columns="late")], axis=1); w["ttm"] = ttm
sh = (w.ni / w.eps).where(w.eps.abs() > 1e-6); sh = sh.where(sh > 0); w["sh"] = np.nanmedian(np.array([np.asarray(sh, float)] + [at(sh, ago(n)) for n in range(1, 5)]), axis=0)
w = w[ok].reset_index(drop=True); j = w.j.astype(int).to_numpy(); w["j"] = j; w["t"] = ix.searchsorted(w.time.dt.normalize().to_numpy(), side="right") - 1; w = w[w.t < len(ix) - 1]; j = w.j.to_numpy(); t = w.t.to_numpy()
C, R = P["Cf"], P["R"]; Rf = pd.DataFrame(R).ffill(limit=5).to_numpy(); w["v20"] = np.nan_to_num(P["v20"][t, j]); w["px"] = Rf[t, j]
fx = np.where(w.ccy.fillna("").str.contains("USD"), w.fxr.where(w.fxr > 5000, 15500.), 1.); mc = w.sh * w.px
w["ey"] = (4 * w.Qni * fx / mc).clip(-1, 1); w["ey4"] = (w.ttm * fx / mc).clip(-1, 1); w["bp"] = (w.eqy * fx / mc).clip(-5, 20); w["dni_p"] = (w.dni * fx / mc).clip(-1, 1); fu += ["ey", "ey4", "bp", "dni_p"]
hh = pd.DataFrame(C).rolling(252, min_periods=60).max().to_numpy(); ret = pd.DataFrame(C).pct_change(fill_method=None)
pr = {f"r{n}": C[t, j] / C[t - n, j] - 1 for n in (1, 5, 20, 60, 120, 250)}; pr |= {"hi": C[t, j] / hh[t, j], "vol": ret.rolling(60, min_periods=40).std().to_numpy()[t, j], "ma50": C[t, j] / pd.DataFrame(C).rolling(50, min_periods=40).mean().to_numpy()[t, j], "ma200": C[t, j] / pd.DataFrame(C).rolling(200, min_periods=120).mean().to_numpy()[t, j], "lv": np.log10(w.v20 + 1), "hour": w.time.dt.hour}
for k, v in pr.items(): w["p_" + k] = v
liq = np.nan_to_num(P["v20"]) >= 1e9; r = ret.to_numpy(); X = np.where(np.vstack([liq[:1], liq[:-1]]), np.clip(np.nan_to_num(r), -.35, .35), 0).sum(1) / np.maximum(np.vstack([liq[:1], liq[:-1]]).sum(1), 1); ew = np.cumprod(1 + X)
o = P["O"][t + 1, j]; e40 = np.minimum(t + 40, len(ix) - 1); w["y40"] = np.where((t + 40 < len(ix)) & (o > 0), C[e40, j] / o - 1 - (ew[e40] / ew[t] - 1), np.nan)
w.to_parquet(W / "data/ev.parquet"); np.savez(W / "data/px.npz", idx=ix.values.astype("datetime64[ns]").astype("int64"), O=P["O"], C=C, R=Rf, hh=hh.astype("float32"), v20=P["v20"], tick=P["tick"], ara=P["ara"], nosell=P["nosell"], tr=P["tr"], ew=ew, cols=[c[4:] for c in z["cols"]])
import json; json.dump({"fund": fu, "price": ["p_" + k for k in pr]}, open(W / "data/facts.json", "w")); u = w[w.v20 >= 1.5e9]; print(len(fu), "report facts", len(pr), "price facts; liquid reports a year", u.groupby(u.time.dt.year).size().to_dict()); print("filled", u[fu].notna().mean().round(2).to_dict())
