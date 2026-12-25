/* One netted account for every test of this lab. Same fills, fees, ticks, lots, 5% volume limit and write-off as round22/review_idx_books_2/vb.c (checked equal in ix.py).
   New: buy and sell prices of their own (XB, XS), a band for every name and day (BN, share of equity; row t-1 is used at t), trading to the edge of the band (edge), a tick charge of its own (tc), and the costs split into fees and ticks. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f; typedef unsigned char u;
typedef struct { const f *F,*adj,*tk,*v20; const u *nobuy,*nosell,*tr; int N; } M;
#define A(x,t,j) (m->x[(long)(t)*N+(j)])
#define mn(a,b) ((a)<(b)?(a):(b))
static const double*G; static int cmp(const void*x,const void*y){double a=G[*(const int*)x],b=G[*(const int*)y];return a>b?-1:a<b;}
void account(const M*m,const f*XB,const f*XS,int a,int b,const double*W,const double*rate,const f*BN,double cap,double cx,double tc,double cmax,double edge,double*out,double*turn,double*inv,double*fee,double*tick,f*H){
  int N=m->N; double*sh=calloc(N,8),*cur=calloc(N,8),*gap=calloc(N,8),cash=1,eq=1; int*idle=calloc(N,4),*o=malloc(N*4L);
  for(int t=a;t<b;t++){ const double*w=W+(long)(t-1)*N; const f*bn=BN+(long)(t-1)*N,*pb=XB+(long)t*N,*ps=XS+(long)t*N; double e=cash,sc=cap/eq;
    for(int j=0;j<N;j++){cur[j]=0; if(sh[j]>0){cur[j]=sh[j]*(A(tr,t,j)?ps[j]:A(F,t-1,j));e+=cur[j];}}
    for(int j=0;j<N;j++){ gap[j]=mn(w[j],cmax)*e-cur[j]; o[j]=j; double bd=bn[j]*e; if(sh[j]<=0||A(nosell,t,j))continue; if(w[j]>0&&-gap[j]<=bd)continue;
      double g=w[j]>0?-gap[j]-edge*bd:0,lot=100*ps[j]/A(adj,t,j)/sc,n=w[j]<=0?sh[j]:mn(sh[j],floor(g/lot+1e-9)*lot/ps[j]); if(n<=0)continue;
      double tk=cx*tc*A(tk,t,j),got=n*(ps[j]-tk)*(1-.0025*cx); fee[t]+=n*(ps[j]-tk)*.0025*cx/e; tick[t]+=n*tk/e;
      cash+=got;turn[t]+=n*ps[j]/e;sh[j]-=n;if(sh[j]<1e-15)sh[j]=0; }
    G=gap;qsort(o,N,4,cmp);
    for(int i=0;i<N;i++){int j=o[i]; if(gap[j]<=0)break; double bd=bn[j]*e; if(gap[j]<=bd||w[j]<=0||A(nobuy,t,j))continue;
      double tk=cx*tc*A(tk,t,j),px=pb[j]+tk,lot=100*px/A(adj,t,j)/sc,n=floor(mn(mn(gap[j]-(sh[j]>0?edge*bd:0),.05*A(v20,t-1,j)/sc),cash/(1+.0015*cx))/lot+1e-9); if(n<1)continue;
      double pay=n*lot*(1+.0015*cx); fee[t]+=n*lot*.0015*cx/e; tick[t]+=n*lot/px*tk/e; cash-=pay;sh[j]+=n*lot/px;turn[t]+=n*lot/e; }
    double v=cash,iv=0; for(int j=0;j<N;j++){ if(sh[j]<=0)continue; double x=sh[j]*A(F,t,j); if(A(tr,t,j))idle[j]=0; else if(++idle[j]>=60){cash+=.5*x;v+=.5*x;sh[j]=0;idle[j]=0;continue;} iv+=x; }
    double in=cash>0?cash*rate[t]:0; cash+=in;v+=iv+in; if(H)for(int j=0;j<N;j++)H[(long)t*N+j]=sh[j]*A(F,t,j)/v; inv[t]=iv/v;out[t]=v/eq-1;eq=v; }
  free(sh);free(cur);free(gap);free(idle);free(o); }
