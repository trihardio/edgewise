"""Both lean accounts in one (the form in the main accounts), with the Binance + Gate half trading the 20 picked versions (as the live book does) or all 243 (as round 22's portfolio lab assumed)."""
exec(open("scripts/research/round23/all_versions/lean2.py", encoding="utf-8").read().split("assert all(KEY")[0])
z = np.load(RES / "round22/review_coin_books_2/data/w.npz"); Gx, BG = z["Gx"].astype(float), z["BG"].astype(float); P20, A243 = weights(20), weights(0); m = (days >= "2024-07-01"); print("my 243 against the reviewer's weights, largest gap", float(np.abs(A243[m] - BG[m]).max()))
P20[~m] = BG[~m]; cx = {}
for nm, w in (("pick20", P20), ("all243", BG)):
    for c in (1., 2.): cx[nm, c] = roll_band(ban((w + Gx) / 2, bad), cost=c)[0]
    show(f"two leans in one, Binance + Gate half {nm}", cx[nm, 1.], cx[nm, 2.]); trial("lean_two_in_one", nm, 20 if nm == "pick20" else 243, st(cx[nm, 1.]), st(cx[nm, 2.]))
print("all 243 minus 20, t:", *map(float, diff_t(cx["all243", 1.], cx["pick20", 1.])), "2x", *map(float, diff_t(cx["all243", 2.], cx["pick20", 2.])))
