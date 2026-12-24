from lib import *
m, px, r, k, s = panel()
print(px.index[0], px.index[-1], len(px))
print("last real price", {c: str(px[c].last_valid_index())[:10] for c in C if px[c].last_valid_index() < pd.Timestamp("2026-12-15")})
print("start", {c: px[c].first_valid_index().year for c in C})
t = pd.DataFrame({"flat24": (r["2024-04":] == 0).mean(), "flat_all": (r["2000":"2023"] == 0).mean(), "maxabs24": r["2024-04":].abs().max(), "maxabs": r["2000":"2023"].abs().max(), "carry24ok": k["2024-04":].notna().mean(), "carry_med": k["2010":"2023"].median(), "carry_med24": k["2024-04":].median(), "sprok": s["2000":"2023"].notna().mean()})
print(t.round(3).to_string())
