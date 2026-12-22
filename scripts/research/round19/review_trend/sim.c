// Daily portfolio simulator. Weights W[d-1] are decided at close d-1 and traded at open d. Compile: cc -O2 -shared -fPIC
#include <math.h>
#include <string.h>
#include <stdlib.h>
// last[i]: final bar of coin i. px NaN when no bar. delist: extra loss taken when a held coin's bars end.
void sim(int T,int N,const double*op,const double*cl,const int*last,const double*cost,const double*W,
         double delist,double*ret,double*expo,double*turn){
  double*h=calloc(N,8),*pc=calloc(N,8); int*act=malloc(N*4),na=0; char*in=calloc(N,1);
  for(int d=1;d<T;d++){
    const double*w=W+(long)(d-1)*N,*o=op+(long)d*N,*c=cl+(long)d*N,*p=cl+(long)(d-1)*N;
    for(int i=0;i<N;i++) if(!in[i]&&w[i]!=0){in[i]=1;act[na++]=i;}
    double g=0; // gain overnight
    for(int a=0;a<na;a++){int i=act[a]; if(h[i]!=0&&isfinite(o[i])){double r=o[i]/pc[i]; g+=h[i]*(r-1); h[i]*=r; pc[i]=o[i];}}
    double e=1+g,tc=0,tv=0;
    for(int a=0;a<na;a++){int i=act[a];
      if(isfinite(o[i])){double t=w[i]*e,dl=fabs(t-h[i]); tc+=dl*cost[i]; tv+=dl; h[i]=t; pc[i]=o[i];}
      else if(h[i]!=0&&d>last[i]){tc+=fabs(h[i])*(cost[i]+delist); tv+=fabs(h[i]); h[i]=0;}}
    e-=tc; double g2=0,ex=0;
    for(int a=0;a<na;a++){int i=act[a]; ex+=fabs(h[i]); if(h[i]!=0&&isfinite(c[i])){double r=c[i]/pc[i]; g2+=h[i]*(r-1); h[i]*=r; pc[i]=c[i];}}
    e+=g2; ret[d]=e-1; expo[d]=ex; turn[d]=tv;
    int m=0; for(int a=0;a<na;a++){int i=act[a]; h[i]/=e; if(h[i]!=0) act[m++]=i; else in[i]=0;} na=m;
  }
  free(h);free(pc);free(act);free(in);
}
// top[d][0..9] coin ids in score order (-1 none), mult[d][N] slot multiplier or NULL, gate[d] 0/1
void weights(int T,int N,const int*top,const double*mult,const unsigned char*gate,int K,int H,double*W){
  memset(W,0,(size_t)T*N*8);
  for(int d=0;d<T;d++) if(gate[d]) for(int k=0;k<K;k++){int i=top[d*10+k]; if(i<0)break;
    double x=1.0/K/H*(mult?mult[(long)d*N+i]:1.0); for(int j=0;j<H&&d+j<T;j++) W[(long)(d+j)*N+i]+=x;}
}
