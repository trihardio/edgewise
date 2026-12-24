from r1_books import R, L
LAB={'flow_v2':'round19/flowbook/returns_flow_v2.csv','flow_machine':'round19/flowbook/returns_flow_machine.csv','ml_book':'round19/ml_crypto/returns_ml_chooser_gross1.csv','picker':'round19/ml_crypto/returns_ml_picker_chooser_gross1.csv','miner':'round20/review_alpha_miner/returns_miner_all_corrected.csv'}
def path(b): return R+LAB[b] if b in LAB else L+f'R_{b}.csv'
