// One coin, one position at a time, short, fixed quantity, 1h path. All P&L is per $1 of entry notional.
// b: n x 7 (hour, open, high, low, close, qv, funding rate stamped at this hour). sig: entry bar index list with stop distance (fraction).
#include <math.h>
typedef struct { double tgt, part_r, part, be_r, trail, hard; int tstop, stop_tf; double fee, slip; int gap; } P;
// tgt: target in R (0 none). part_r/part: take `part` at part_r R. be_r: stop to entry after be_r R (0 none).
// trail: after each UTC day, stop = min(stop, lowest daily close + trail * d * entry) (0 none).
// stop_tf: 1 = touch; 4 / 24 = judged on closes of that many hours, filled at the next open; hard = disaster stop at hard*R by touch.
// out rows: entry bar, exit bar, R net, pnl net, reason; marks rows: trade no, day number, pnl of that day, exposure at day end
int run(const double *b, int n, const int *ei, const double *dist, int m, const P *p, double *out, double *mk, int *nmk, int mkcap){
  int k=0, last=-1, q=0;
  for(int s=0;s<m;s++){
    int i0=ei[s]; double d=dist[s];
    if(i0<=last || i0>=n || !(d>0)) continue;
    #define B(i,j) b[(long)(i)*7+(j)]
    double raw=B(i0,1), e=raw*(1-p->slip), stop=e*(1+d), hard=e*(1+d*p->hard), tg=p->tgt>0?e*(1-p->tgt*d):-1, pt=p->part>0?e*(1-p->part_r*d):-1;
    if(stop<=raw) continue;
    double qty=1.0/e, open=1.0, pnl=-p->fee, day_pnl=-p->fee, lastp=e, lowc=e, best=e; int part=0, be=0, why=0, i; double px=0; int moved=0;
    long day=(long)floor(B(i0,0)/24);
    int endlim=i0+p->tstop*24;
    #define CLOSEQ(f,price) { double pr=(price); double g=(f)*qty*(lastp-pr) - (f)*qty*pr*p->fee; pnl+=g; day_pnl+=g; open-=(f); }
    for(i=i0;i<n;i++){
      long dd=(long)floor(B(i,0)/24);
      if(dd!=day){ if(q<mkcap){ mk[q*4]=k; mk[q*4+1]=day; mk[q*4+2]=day_pnl; mk[q*4+3]=open*qty*lastp; q++; } day_pnl=0; day=dd; }
      if(i>i0 && B(i,6)!=0){ double g=open*qty*B(i,1)*B(i,6); pnl+=g; day_pnl+=g; }          // short receives a positive rate
      double o=B(i,1),h=B(i,2),l=B(i,3),c=B(i,4);
      if(why){ CLOSEQ(open, o*(1+p->slip)); break; }                                          // close stop from the previous bar
      if(i>=endlim){ why=3; CLOSEQ(open, o*(1+p->slip)); break; }
      double hs = (p->stop_tf==1||moved)? stop : hard;                                        // moved stops (BE, trail) work by touch
      double xs=p->gap*1e-4;                                                                  // stress: extra slippage on stop fills, in bps
      if(o>=hs){ why=1; CLOSEQ(open, o*(1+p->slip+xs)); break; }
      if(h>=hs){ why=1; CLOSEQ(open, hs*(1+p->slip+xs)); break; }                                // stop before target inside a bar
      if(!part && pt>0 && l<=pt){ part=1; CLOSEQ(p->part*open, fmin(o,pt)*(1+p->slip)); }
      if(tg>0 && l<=tg){ why=2; CLOSEQ(open, fmin(o,tg)*(1+p->slip)); break; }
      if(l<best) best=l;
      { double g=open*qty*(lastp-c); pnl+=g; day_pnl+=g; lastp=c; }
      if(p->be_r>0 && !be && best<=e*(1-p->be_r*d)){ be=1; double ns=e*(1-2*p->fee-2*p->slip); if(ns<stop && c<ns){stop=ns; moved=1;} else be=0; }
      int hr=((int)B(i,0))%24;
      if(p->stop_tf>1 && !moved && (hr+1)%p->stop_tf==0 && c>stop) why=1;
      if(p->trail>0 && hr==23){ if(c<lowc) lowc=c; double ns=lowc+p->trail*d*e; if(ns<stop && c<ns){ stop=ns; if(p->stop_tf==1) moved=0; } if(p->stop_tf>1 && c>stop) why=1; }
    }
    if(i>=n){ i=n-1; why=4; CLOSEQ(open, B(i,4)*(1+p->slip)); }                                // last traded bar: delisted or end of data
    if(q<mkcap){ mk[q*4]=k; mk[q*4+1]=day; mk[q*4+2]=day_pnl; mk[q*4+3]=0; q++; }
    out[k*5]=i0; out[k*5+1]=i; out[k*5+2]=pnl/d; out[k*5+3]=pnl; out[k*5+4]=why; k++; last=i;
  }
  *nmk=q; return k;
}
