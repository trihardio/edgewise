// my own simulator. events sorted by day then best score; buy at the open (eo = open/close, finite) or the close (nan); 1/n of equity; sell at close of day i+H
#include <math.h>
#include <string.h>
int sim(int T,int N,const float*R,int m,const int*ei,const int*ej,const double*eo,const double*hc,int H,int n,const double*idle,int s0,double*ret,double*inv,int*tk,double*tr){
  double cash=1,eq=1,v[512],v0[512];int pj[512],px[512],pk[512],np=0,k=0,nt=0;
  memset(ret,0,8L*T);memset(inv,0,8L*T);while(k<m&&ei[k]<s0)k++;
  for(int t=s0;t<T;t++){
    cash*=1+idle[t];int k0=k;while(k<m&&ei[k]==t)k++;
    for(int pass=0;pass<2;pass++){
      if(pass==1){ // the day passes, then exits at the close
        for(int p=0;p<np;p++)if(px[p]>=0)v[p]*=1+R[(long)t*N+pj[p]];else px[p]=t+H;   // bought today: open to close already inside v
        for(int p=0;p<np;)if(t>=px[p]){double x=v[p]*(1-hc[pk[p]]);cash+=x;tk[nt]=pk[p];tr[nt++]=x/v0[p]-1;np--;v[p]=v[np];v0[p]=v0[np];pj[p]=pj[np];px[p]=px[np];pk[p]=pk[np];}else p++;
      }
      for(int q=k0;q<k;q++){int op=isfinite(eo[q]);if(op!=(pass==0)||np>=n)continue;
        int held=0;for(int p=0;p<np;p++)held|=pj[p]==ej[q];if(held)continue;
        double e=cash;for(int p=0;p<np;p++)e+=v[p];double w=e/n<cash?e/n:cash;if(w<.2*e/n)continue;
        cash-=w;v[np]=w*(1-hc[q])*(op?1/eo[q]:1);v0[np]=w;pj[np]=ej[q];pk[np]=q;px[np]=op?-1:t+H;np++;}
    }
    double e=cash;for(int p=0;p<np;p++)e+=v[p];ret[t]=e/eq-1;eq=e;inv[t]=1-cash/e;
  }
  return nt;}
