"""The phrase list, in order of how much each is wanted. 8-K includes the attached press releases."""
from fts import pull
NT = "NT 10-K,NT 10-Q"
L = [("nt_restate", '"restatement" OR "restate" OR "restated"', NT), ("nt_weak", '"material weakness" OR "material weaknesses"', NT), ("nt_doubt", '"going concern" OR "substantial doubt"', NT), ("nt_invest", '"investigation" OR "audit committee"', NT),
     ("nt_loss", '"net loss"', NT), ("nt_impair", '"impairment"', NT), ("nt_auditor", '"new auditor" OR "newly engaged" OR "change in auditors" OR "successor auditor" OR "independent registered public accounting firm"', NT), ("nt_acq", '"acquisition"', NT),
     ("trialmiss", '"did not meet the primary endpoint" OR "did not meet its primary endpoint" OR "did not achieve statistical significance"', "8-K"),
     ("specdiv", '"special cash dividend"', "8-K"), ("guideup", '"raises full year" OR "raised its full year" OR "increases full year guidance" OR "raising our full year"', "8-K"),
     ("guidecut", '"withdrawing its" OR "lowers full year" OR "lowered its full year" OR "reduces full year guidance"', "8-K"),
     ("crl", '"complete response letter" OR "clinical hold"', "8-K"), ("trialhit", '"met its primary endpoint" OR "met the primary endpoint"', "8-K"),
     ("initdiv", '"initiation of a quarterly" OR "initiates quarterly" OR "initiate a quarterly" OR "first quarterly cash dividend"', "8-K"),
     ("subpoena", '"subpoena" OR "Wells notice" OR "civil investigative demand"', "8-K"), ("cooper", '"cooperation agreement"', "8-K"), ("dutch", '"accelerated share repurchase" OR "modified Dutch auction"', "8-K"),
     ("forbear", '"forbearance agreement"', "8-K"), ("indexadd", '"join the S&P" OR "added to the Russell" OR "Russell 3000"', "8-K"), ("nbo", '"non-binding proposal" OR "unsolicited proposal"', "8-K"),
     ("stratalt", '"strategic alternatives"', "8-K"), ("k_mw", '"not effective" "material weakness"', "10-K"),
     ("shortrep", '"short seller" OR "short sellers" OR "short report"', "8-K"), ("cequity", '"committed equity" OR "equity line of credit" OR "standby equity purchase agreement"', "8-K"),
     ("prefund", '"pre-funded warrants"', "8-K"), ("cfoexit", '"resigned as Chief Financial Officer" OR "resignation as Chief Financial Officer" OR "resign as Chief Financial Officer" OR "resign from her position as Chief Financial Officer" OR "resign from his position as Chief Financial Officer"', "8-K"),
     ("guideup2", '"raises guidance" OR "raises outlook" OR "raises fiscal" OR "increases guidance" OR "increases outlook" OR "raised guidance" OR "raising guidance" OR "raising our outlook" OR "raises annual"', "8-K"),
     ("record", '"record quarterly revenue" OR "record revenue"', "8-K"), ("treasury", '"bitcoin treasury" OR "digital asset treasury" OR "crypto treasury"', "8-K"), ("namechg", '"change its name to" OR "changed its name to" OR "corporate name change"', "8-K"),
     ("doubt", '"substantial doubt"', "10-Q,10-K")]
if __name__ == "__main__":
    for n, q, f in L: pull(n, q, f, 2010, 2026)
