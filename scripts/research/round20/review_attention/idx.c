#include <math.h>
#include <string.h>
#include <stdlib.h>
/* one long-only book on IDX. day t: sells then buys at the open, decided on the close of t-1. prices adjusted; fac = adj/quoted */
static double tick(double p){return p<200?1:p<500?2:p<2000?5:p<5000?10:25;}
static double lim(double p){return p<=200?.35:p<=5000?.25:.20;}
void sim(int T,int N,const float*O,const float*H,const float*L,const float*C,const float*F,const unsigned char*tr,const float*S,const float*MA,int hold,int slots,double k,double cash0,double*ret,int*nt,double*tret,int*tcode,int maxt){
  double *sh=calloc(N,8),*en=calloc(N,8);int*age=calloc(N,4);unsigned char*ex=calloc(N,1);double*last=calloc(N,8);
  double cash=cash0,eq=cash0;int held=0;*nt=0;
  for(int i=0;i<N;i++)last[i]=NAN;
  for(int t=1;t<T;t++){const float*o=O+(long)t*N,*h=H+(long)t*N,*l=L+(long)t*N,*c=C+(long)t*N,*f=F+(long)t*N;const unsigned char*q=tr+(long)t*N;const float*s=S+(long)(t-1)*N;const float*pc=C+(long)(t-1)*N;
    for(int i=0;i<N;i++)if(sh[i]>0&&ex[i]&&q[i]&&o[i]>0){double rp=o[i]/f[i],pp=pc[i]/f[i];
      if(h[i]==l[i]&&rp<pp*.94)continue;                       /* locked at the lower limit all day */
      double px=(rp-k*tick(rp))*f[i];double got=sh[i]*px*(1-.0025*k);cash+=got;held--;
      if(*nt<maxt){tret[*nt]=got/en[i]-1;tcode[*nt*3]=i;tcode[*nt*3+1]=t-age[i];tcode[*nt*3+2]=t;(*nt)++;}
      sh[i]=0;ex[i]=0;age[i]=-t;}
    while(held<slots){int b=-1;double bv=0;
      for(int i=0;i<N;i++)if(s[i]>bv&&sh[i]==0&&age[i]!=-t){bv=s[i];b=i;}
      if(b<0)break;
      double rp=o[b]/f[b],pp=pc[b]/f[b];int can=q[b]&&o[b]>0&&!(rp>=pp*(1+lim(pp))-tick(pp*(1+lim(pp)))-1e-6);  /* an open at the upper limit cannot be bought */
      age[b]=-t;if(!can)continue;
      double px=(rp+k*tick(rp)),per=eq/slots;if(per>cash)per=cash;double lots=floor(per/(px*(1+.0015*k))/100);if(lots<1)continue;
      sh[b]=lots*100/f[b];en[b]=lots*100*px*(1+.0015*k);cash-=en[b];age[b]=0;held++;}
    double e=cash;const float*m=MA?MA+(long)t*N:0;
    for(int i=0;i<N;i++)if(sh[i]>0){if(c[i]>0)last[i]=c[i];e+=sh[i]*last[i];age[i]++;if(m?(c[i]<m[i]):(age[i]>=hold))ex[i]=1;}
    ret[t]=e/eq-1;eq=e;}
  free(sh);free(en);free(age);free(ex);free(last);}
