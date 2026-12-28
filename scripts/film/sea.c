// Loopable ocean renderer. Reads a prefiltered environment (float RGB, L blur levels)
// and writes rgb24 frames. The sea is a sum of gravity waves whose frequencies are
// whole multiples of 1/T, so the last frame meets the first.
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define NW 72
static float kx[NW],ky[NW],km[NW],am[NW],ph[NW];static int wn[NW];
static float *env;static int EW,EH,L;static float AZ,EL; // env covers +-AZ, 0..EL (rad)
static const float LV[6]={0,.012f,.03f,.07f,.15f,.32f};
static float rnd(void){return rand()/(float)RAND_MAX;}
static inline void tex(int l,float az,float el,float*o){
  float x=(az/AZ*.5f+.5f)*(EW-1),y=(1-el/EL)*(EH-1);
  if(x<0)x=0;if(x>EW-1.001f)x=EW-1.001f;if(y<0)y=0;if(y>EH-1.001f)y=EH-1.001f;
  int X=x,Y=y;x-=X;y-=Y;float*p=env+((size_t)l*EH*EW+(size_t)Y*EW+X)*3,*q=p+EW*3;
  for(int c=0;c<3;c++)o[c]=(p[c]*(1-x)+p[c+3]*x)*(1-y)+(q[c]*(1-x)+q[c+3]*x)*y;}
static void look(float az,float el,float s,float*o){
  int l=0;while(l<L-2&&s>LV[l+1])l++;float f=(s-LV[l])/(LV[l+1]-LV[l]);if(f>1)f=1;if(f<0)f=0;
  float a[3],b[3];tex(l,az,el,a);tex(l+1,az,el,b);for(int c=0;c<3;c++)o[c]=a[c]+(b[c]-a[c])*f;}
int main(int c,char**v){
  // env EW EH L AZ EL W H hfov horizon camh amp T frames f0 f1 out
  EW=atoi(v[2]);EH=atoi(v[3]);L=atoi(v[4]);AZ=atof(v[5]);EL=atof(v[6]);
  int W=atoi(v[7]),H=atoi(v[8]);float hf=atof(v[9]),hz=atof(v[10]),ch=atof(v[11]),amp=atof(v[12]),T=atof(v[13]);
  int N=atoi(v[14]),f0=atoi(v[15]),f1=atoi(v[16]);
  size_t n=(size_t)EW*EH*3*L;env=malloc(n*4);FILE*f=fopen(v[1],"rb");if(fread(env,4,n,f)!=n)return 1;fclose(f);
  srand(11);
  for(int i=0;i<NW;i++){float lam=15.f*powf(.16f/15.f,i/(NW-1.f)),k=6.28318f/lam;
    float th=-1.25f+(rnd()+rnd()+rnd()-1.5f)*1.5f;
    kx[i]=k*cosf(th);ky[i]=k*sinf(th);km[i]=k;ph[i]=rnd()*6.28318f;
    wn[i]=(int)roundf(sqrtf(9.81f*k)*T/6.28318f*.8f);if(wn[i]<1)wn[i]=1;
    am[i]=amp*.0105f*powf(lam,.80f)*(lam>5?.75f:1);}
  f=fopen(v[17],"wb");unsigned char*row=malloc(W*3);
  float F=W*.5f/tanf(hf*.5f);
  for(int fr=f0;fr<f1;fr++){float P[NW];for(int i=0;i<NW;i++)P[i]=ph[i]+6.28318f*wn[i]*fr/N;
   for(int y=0;y<H;y++){for(int x=0;x<W;x++){float acc[3]={0,0,0};
     int SS=y>H*hz-3?2:1;
     for(int s=0;s<SS*SS;s++){
      float px=x+(s%SS+.5f)/SS-W*.5f,py=H*hz-(y+(s/SS+.5f)/SS);
      float dx=px/F,dz=py/F,il=1/sqrtf(1+dx*dx+dz*dz);float D[3]={dx*il,il,dz*il},o[3];
      float az=atanf(dx);
      if(D[2]>=-.0004f){look(az,atanf(dz/sqrtf(1+dx*dx)),0,o);}
      else{
       float top=.5f*amp,t=(ch-top)/-D[2],te=(ch+top)/-D[2];if(te>900)te=900;if(t>900)t=900;
       int M=t<700?34:1;float st=(te-t)/M,pt=t;
       #define HGT(tt,r) {float X=D[0]*(tt),Y=D[1]*(tt);r=ch+D[2]*(tt);for(int i=0;i<26;i++)r-=am[i]*sinf(kx[i]*X+ky[i]*Y+P[i]);}
       if(M>1){float h;for(int m=0;m<M;m++){HGT(t,h);if(h<0)break;pt=t;t+=st;}
         float a=pt,b=t;for(int m=0;m<5;m++){float mid=.5f*(a+b);HGT(mid,h);if(h<0)b=mid;else a=mid;}t=.5f*(a+b);}
       else t=ch/-D[2];
       float X=D[0]*t,Y=D[1]*t,sx=0,sy=0,var=0,foot=t/F/SS,fy=foot/fmaxf(-D[2],.01f);
       for(int i=0;i<NW;i++){float a=am[i]*km[i];
         float q=(kx[i]*foot)*(kx[i]*foot)+(ky[i]*fy)*(ky[i]*fy),w=expf(-q*.22f);
         if(w>.01f){float cc=cosf(kx[i]*X+ky[i]*Y+P[i])*a*w/km[i];sx+=cc*kx[i];sy+=cc*ky[i];}
         var+=.5f*a*a*(1-w*w);}
       float nl=1/sqrtf(1+sx*sx+sy*sy),nx=-sx*nl,ny=-sy*nl,nz=nl;
       float dn=D[0]*nx+D[1]*ny+D[2]*nz;if(dn>-.02f)dn=-.02f;
       float R[3]={D[0]-2*dn*nx,D[1]-2*dn*ny,D[2]-2*dn*nz};
       float sv=sqrtf(var);float el=asinf(fabsf(R[2]))+.55f*sv*fminf(1,.08f/fmaxf(-D[2],.001f)),ra=atan2f(R[0],R[1]);
       look(ra,el,sv*1.5f,o);
       float fre=.02f+.98f*powf(1+dn,5);fre=fre*.95f+.045f;
       float body[3]={.0025f,.0085f,.0125f};float up=.5f+.5f*nz;
       for(int q=0;q<3;q++)o[q]=o[q]*fre*1.3f+body[q]*up;
       float hzf=expf(-t/520.f);float hh[3];look(az,.004f,.07f,hh);for(int q=0;q<3;q++)o[q]=o[q]*hzf+hh[q]*(1-hzf)*.72f;
      }
      for(int q=0;q<3;q++){float u=o[q];acc[q]+=u;}}
     float vx=(x-W*.5f)/W,vy=(y-H*.5f)/H,vg=1-.55f*(vx*vx*1.5f+vy*vy*.7f);
     for(int q=0;q<3;q++){float u=acc[q]/(SS*SS)*vg;u=u*(2.51f*u+.03f)/(u*(2.43f*u+.59f)+.14f);
       u=powf(u<0?0:u>1?1:u,1/2.2f);row[x*3+q]=(unsigned char)(u*255+.5f);}
    }fwrite(row,1,W*3,f);}}
  fclose(f);return 0;}
