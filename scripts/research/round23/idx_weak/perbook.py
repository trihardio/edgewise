from pooled import *
for b in B:
    q = pd.read_parquet(ME / f"data/ey_{b}.parquet")["2021":].fillna(0); a = np.array([st(q[c]) for c in q if c.startswith("twin")]); z, y, l = st(q.vote), st(q.base), st(q["0.3|0"]); print(f"{b:10s} {y[0]:.1f} to {z[0]:.1f}, Sh {y[1]:.2f} to {z[1]:.2f}, twins {a[:,0].mean()-y[0]:+.1f}, beats {100*(a[:,0]<z[0]).mean():.0f}% / {100*(a[:,1]<z[1]).mean():.0f}% | lowest 30% until next report {l[0]-y[0]:+.1f}")
