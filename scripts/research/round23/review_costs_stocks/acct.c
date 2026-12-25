/* Reviewer's IDX account (round 23). Decisions of the close t-1 fill at P[t]. mode 0: trade to the target. pre=1: what to trade is fixed in shares at the last close, not seen at the fill price; pre=2: whether and to which share is fixed at the last close, the size at the fill (as stock_book.py does). mode 1: trade to the near edge of the band.
   ent: gap needed to open a name (<0 = the band). skip: chance that a resize (not an entry or exit) is left out that day, for the luck check. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f; typedef unsigned char u;
static const double *K; static int by(const void*a,const void*b){double x=K[*(const int*)a],y=K[*(const int*)b];return x>y?-1:x<y;}
void run(int N,int a,int b,const f*P,const f*F,const f*adj,const f*tk,const f*v20,const u*nobuy,const u*nosell,const u*tr,const f*W,int lag,const double*rate,const double*B,int mode,double cap,double cx,double cmax,double ent,double skip,unsigned seed,int pre,
         double*ret,double*turn,double*cost,double*inv,double*pnl){
  double*q=calloc(N,8),*v=calloc(N,8),*d=calloc(N,8); int*id=malloc(4L*N),*idle=calloc(N,4); double cash=1,eq=1; srandom(seed);
  for(int t=a;t<b;t++){ long o=(long)t*N,y=o-N; const f*w=W+(long)(t-1-lag)*N; double e=cash,bd=B[t],sc=cap/eq; /* the account is Rp cap every day: lots and the 5% of value limit */
    for(int j=0;j<N;j++){ v[j]=q[j]>0?q[j]*(tr[o+j]?P[o+j]:F[y+j]):0; e+=v[j]; if(q[j]>0)pnl[j]+=v[j]-q[j]*F[y+j]; }
    double ed=e; if(pre){ed=cash;for(int j=0;j<N;j++)if(q[j]>0)ed+=q[j]*F[y+j];}
    int n=0; for(int j=0;j<N;j++){ if(q[j]<=0&&w[j]<=0)continue; double g=fmin(w[j],cmax),c=(pre?q[j]*F[y+j]:v[j])/ed,to=c;
      if(g<=0)to=0; else if(q[j]<=0){ if(g>(ent<0?bd:ent))to=g; } else if(fabs(g-c)>bd&&(skip<=0||random()/2147483648.>=skip)) to=mode?(c>g?g+bd:g-bd):g;
      d[j]=(to-c)*ed; if(pre==1&&to!=c&&tr[o+j]&&F[y+j]>0)d[j]*=P[o+j]/F[y+j]; if(pre==2&&to!=c){double z=to*e-v[j]; d[j]=(to-c)*z>0?z:0;} if(to!=c&&tr[o+j])id[n++]=j; }
    for(int k=0;k<n;k++){int j=id[k]; if(d[j]>=0||nosell[o+j])continue; double p=P[o+j],lot=100*p/adj[o+j]/sc,x=w[j]<=0?v[j]:fmin(v[j],floor(-d[j]/lot+1e-9)*lot); if(x<=0)continue;
      double c=x*.0025*cx+x/p*cx*tk[o+j]; cash+=x-c; q[j]-=x/p; if(q[j]*p<1e-12)q[j]=0; turn[t]+=x/e; cost[t]+=c/e; pnl[j]-=c; }
    K=d; qsort(id,n,4,by);
    for(int k=0;k<n;k++){int j=id[k]; if(d[j]<=0)break; if(nobuy[o+j])continue; double p=P[o+j],pay=p+cx*tk[o+j],lot=100*pay/adj[o+j]/sc,x=fmin(fmin(d[j],.05*v20[y+j]/sc),cash/(1+.0015*cx)); x=floor(x/lot+1e-9)*lot; if(!(x>0))continue;
      double fee=x*.0015*cx; cash-=x+fee; q[j]+=x/pay; turn[t]+=x/e; double c=fee+x/pay*cx*tk[o+j]; cost[t]+=c/e; pnl[j]-=c; }
    double s=0; for(int j=0;j<N;j++) if(q[j]>0){ double p=tr[o+j]?P[o+j]:F[y+j],x=q[j]*F[o+j]; pnl[j]+=x-q[j]*p; if(tr[o+j])idle[j]=0; else if(++idle[j]>=60){cash+=.5*x;pnl[j]-=.5*x;q[j]=0;idle[j]=0;continue;} s+=x; }
    cash+=cash>0?cash*rate[t]:0; double z=cash+s; ret[t]=z/eq-1; inv[t]=s/z; eq=z; }
  free(q);free(v);free(d);free(id);free(idle); }
