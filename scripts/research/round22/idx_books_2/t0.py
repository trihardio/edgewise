"""Check: my engine gives the reviewer's Vote Book back, then the band by hand."""
from eng import *
s = D("old"); assert all(v.flags.c_contiguous for v in s.a.values()); W = np.load(RR / "round20/review_idx_improve/data/final_W.npz")["W"].astype("float64"); r = pd.read_csv(RR / "round20/review_idx_improve/returns_rebuilt_idx_vote_book.csv", parse_dates=["date"]).set_index("date").ret
b = s.account(W); x = b["ret"].reindex(r.index); print("max daily gap to the reviewer", float((x - r).abs().max())); line("reviewer", r); base = b["ret"]; line("mine", base); i = s.at('2011-01-01')
for cx in (1., 2.):
    b0 = s.account(W, cx=cx)["ret"]
    for bd in (.0025, .005, .01, .015, .02, .025, .03, .035, .04, .045, .05, .06, .08):
        q = s.account(W, cx=cx, band=bd); z = st(q["ret"], b0); print(f"cx{cx:.0f} band {bd:.4f} {z['cagr']:.1f}% Sh {z['sh']:.2f} DD {z['dd']:.1f} dSh {z['dsh']:+.2f} eq {z['eq']:.1f} t/o {q['turn'][i:].mean() * 243:.1f} inv {q['inv'][i:].mean():.2f}")
