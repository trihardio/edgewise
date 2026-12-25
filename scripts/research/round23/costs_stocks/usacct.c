/* Filing Drift as ONE account: orders of several versions (own slots, own holding time, own weight) share the cash. Same fills as round22/review_us_books_2/sim.c: buy at the open (eo = open/close) or the close (nan), sell at the close of day i+H, one-side cost hc on both.
   Orders sorted by day, open before close, then by version and score. xs = cost multiple at the sale (closing auction). Costs split: spread and open slippage is inside eo. */
#include <math.h>
#include <string.h>
int acct(int T,int N,const float*R,int m,const int*ei,const int*ej,const double*eo,const double*hc,const double*hx,const int*H,const double*wt,const int*ver,const int*nv,const double*idle,int s0,double*ret,double*inv,double*cost,double*turn){
  static double v[4096];static int pj[4096],px[4096],pk[4096]; double cash=1,eq=1;int np=0,k=0,nt=0,cnt[256]={0};
  memset(ret,0,8L*T);memset(inv,0,8L*T);memset(cost,0,8L*T);memset(turn,0,8L*T);while(k<m&&ei[k]<s0)k++;
  for(int t=s0;t<T;t++){ cash*=1+idle[t];int k0=k;while(k<m&&ei[k]==t)k++;
    for(int pass=0;pass<2;pass++){
      if(pass==1){ for(int p=0;p<np;p++)if(px[p]>=0)v[p]*=1+R[(long)t*N+pj[p]];else px[p]=t+H[pk[p]];
        for(int p=0;p<np;)if(t>=px[p]){double c=v[p]*hx[pk[p]];cash+=v[p]-c;cost[t]+=c/eq;turn[t]+=v[p]/eq;cnt[ver[pk[p]]]--;np--;v[p]=v[np];pj[p]=pj[np];px[p]=px[np];pk[p]=pk[np];}else p++; }
      for(int q=k0;q<k;q++){int op=isfinite(eo[q]);if(op!=(pass==0)||cnt[ver[q]]>=nv[q])continue; int held=0;for(int p=0;p<np;p++)held|=pj[p]==ej[q]&&ver[pk[p]]==ver[q];if(held)continue;
        double e=cash;for(int p=0;p<np;p++)e+=v[p];double w=e*wt[q]<cash?e*wt[q]:cash;if(w<.2*e*wt[q])continue;
        cash-=w;cost[t]+=w*hc[q]/eq;turn[t]+=w/eq;v[np]=w*(1-hc[q])*(op?1/eo[q]:1);pj[np]=ej[q];pk[np]=q;px[np]=op?-1:t+H[q];cnt[ver[q]]++;np++;nt++;}
    }
    double e=cash;for(int p=0;p<np;p++)e+=v[p];ret[t]=e/eq-1;eq=e;inv[t]=1-cash/e; }
  return nt;}
