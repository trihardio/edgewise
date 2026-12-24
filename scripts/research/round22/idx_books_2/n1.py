"""Look at the bond notices and the pengurus notices: titles, counts, who files, timing."""
import pandas as pd, pathlib, re
RR = pathlib.Path(__file__).resolve().parents[2]
a = pd.concat([pd.read_parquet(f) for f in sorted((RR / "round19/events/data/idx_ann").glob("*.parquet"))], ignore_index=True); a["t"] = pd.to_datetime(a.TglPengumuman); print(len(a), a.t.min(), a.t.max(), a.groupby(a.t.dt.year).size().to_dict())
low = a.JudulPengumuman.str.lower()
for p in ("jatuh tempo", "pelunasan", "perubahan pengurus|perubahan anggota direksi|perubahan.*komisaris"):
    m = low.str.contains(p, regex=True); b = a[m]; print("\n==", p, len(b), b.code.nunique(), b.groupby(b.t.dt.year).size().to_dict()); print(b.JudulPengumuman.str.replace(r"\[.*?\]", "", regex=True).str.strip().str[:80].value_counts().head(7).to_string()); print(b[["t", "code", "PerihalPengumuman"]].sample(4, random_state=1).assign(PerihalPengumuman=lambda x: x.PerihalPengumuman.astype(str).str[:110]).to_string(index=False)); print(b.code.value_counts().head(12).to_dict())
