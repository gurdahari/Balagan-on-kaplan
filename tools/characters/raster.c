/* Tiny software rasteriser used only to check the character assets (see preview.py).
   gcc -O3 -march=native -shared -fPIC -o raster.so raster.c -lm */
#include <math.h>
#include <string.h>
static inline float minf(float a,float b){return a<b?a:b;} static inline float maxf(float a,float b){return a>b?a:b;}
static inline float edge(const float*a,const float*b,float x,float y){return (b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]);}
/* scr: V x 4 (pixel x, pixel y, depth, 1/w), nrm V x 3 (world), wp V x 3 (world position), uv V x 2 (v down, 0..1)
   tex: RGBA8 (may be null), tint: rgb multiplied where alpha says cloth (if mode & 1), mode&2 = alpha test at cut
   nmap: RGB8 tangent-space normal map (may be null), tan V x 4 */
void raster(int W,int H,int T,const int*ix,const float*scr,const float*nrm,const float*wp,const float*uv,
            int tw,int th,const unsigned char*tex,const unsigned char*nmap,const float*tan4,const float*tint,int mode,float cut,
            const float*light,const float*eye,float*zb,float*out){
  for(int t=0;t<T;t++){
    int a=ix[3*t],b=ix[3*t+1],c=ix[3*t+2]; const float*A=scr+4*a,*B=scr+4*b,*C=scr+4*c;
    if(A[3]<=0||B[3]<=0||C[3]<=0) continue;
    float ar=edge(A,B,C[0],C[1]); if(ar==0) continue;
    int front = ar<0; /* y grows downwards on screen */
    if(!front && (mode&4)) continue;
    int x0=(int)maxf(0,floorf(minf(A[0],minf(B[0],C[0])))),x1=(int)minf(W-1,ceilf(maxf(A[0],maxf(B[0],C[0]))));
    int y0=(int)maxf(0,floorf(minf(A[1],minf(B[1],C[1])))),y1=(int)minf(H-1,ceilf(maxf(A[1],maxf(B[1],C[1]))));
    /* mip-ish: texel footprint of the triangle */
    int step=1;
    if(tex){ float ua=fabsf((uv[2*b]-uv[2*a])*(uv[2*c+1]-uv[2*a+1])-(uv[2*c]-uv[2*a])*(uv[2*b+1]-uv[2*a+1]))*tw*th; float r=sqrtf(ua/fabsf(ar)); step=(int)(r+0.5f); if(step<1)step=1; if(step>16)step=16; }
    float ia=1.f/ar;
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){
      float px=x+.5f,py=y+.5f; float w0=edge(B,C,px,py)*ia,w1=edge(C,A,px,py)*ia,w2=1-w0-w1;
      if(w0<0||w1<0||w2<0) continue;
      float iw=w0*A[3]+w1*B[3]+w2*C[3]; float z=1.f/iw; float*zp=zb+y*W+x; if(z>=*zp) continue;
      float k0=w0*A[3]*z,k1=w1*B[3]*z,k2=w2*C[3]*z;
      float col[3]={.72f,.72f,.72f},al=1;
      float u=0,v=0;
      if(tex){ u=k0*uv[2*a]+k1*uv[2*b]+k2*uv[2*c]; v=k0*uv[2*a+1]+k1*uv[2*b+1]+k2*uv[2*c+1];
        float r=0,g=0,bl=0,aa=0; int n=0; float fx=u*tw-.5f*step,fy=v*th-.5f*step;
        if(step==1){ int ix0=(int)floorf(fx),iy0=(int)floorf(fy); float dx=fx-ix0,dy=fy-iy0;
          for(int j=0;j<2;j++)for(int i=0;i<2;i++){ int X=ix0+i,Y=iy0+j; X=X<0?0:X>=tw?tw-1:X; Y=Y<0?0:Y>=th?th-1:Y; const unsigned char*q=tex+4*(Y*tw+X); float w=(i?dx:1-dx)*(j?dy:1-dy); r+=w*q[0];g+=w*q[1];bl+=w*q[2];aa+=w*q[3]; } n=1; }
        else for(int j=0;j<step;j++)for(int i=0;i<step;i++){ int X=(int)fx+i,Y=(int)fy+j; X=X<0?0:X>=tw?tw-1:X; Y=Y<0?0:Y>=th?th-1:Y; const unsigned char*q=tex+4*(Y*tw+X); r+=q[0];g+=q[1];bl+=q[2];aa+=q[3];n++; }
        col[0]=r/n/255;col[1]=g/n/255;col[2]=bl/n/255;al=aa/n/255;
        if((mode&2)&&al<cut) continue;
        for(int i=0;i<3;i++) col[i]=col[i]*col[i]; /* cheap sRGB decode */
        if((mode&1)){ float m=(1-al)*2; if(m>1)m=1; if(m<0)m=0; float L=.3f*col[0]+.59f*col[1]+.11f*col[2]; for(int i=0;i<3;i++) col[i]=col[i]*(1-m)+m*tint[i]*L; }
        if(mode&8){ col[0]=col[1]=col[2]=al; }
      }
      *zp=z;
      float N[3]; for(int i=0;i<3;i++) N[i]=k0*nrm[3*a+i]+k1*nrm[3*b+i]+k2*nrm[3*c+i];
      float l=sqrtf(N[0]*N[0]+N[1]*N[1]+N[2]*N[2])+1e-9f; for(int i=0;i<3;i++)N[i]/=l;
      if(nmap&&tan4){ float Tn[3]; for(int i=0;i<3;i++) Tn[i]=k0*tan4[4*a+i]+k1*tan4[4*b+i]+k2*tan4[4*c+i]; float s=tan4[4*a+3];
        int X=(int)(u*tw),Y=(int)(v*th); X=X<0?0:X>=tw?tw-1:X; Y=Y<0?0:Y>=th?th-1:Y; const unsigned char*q=nmap+3*(Y*tw+X);
        float nx=q[0]/127.5f-1,ny=q[1]/127.5f-1,nz=q[2]/127.5f-1;
        float Bt[3]={(N[1]*Tn[2]-N[2]*Tn[1])*s,(N[2]*Tn[0]-N[0]*Tn[2])*s,(N[0]*Tn[1]-N[1]*Tn[0])*s};
        float M[3]; for(int i=0;i<3;i++) M[i]=Tn[i]*nx+Bt[i]*ny+N[i]*nz; l=sqrtf(M[0]*M[0]+M[1]*M[1]+M[2]*M[2])+1e-9f; for(int i=0;i<3;i++)N[i]=M[i]/l; }
      if(!front) for(int i=0;i<3;i++)N[i]=-N[i];
      float P[3]; for(int i=0;i<3;i++) P[i]=k0*wp[3*a+i]+k1*wp[3*b+i]+k2*wp[3*c+i];
      float d=N[0]*light[0]+N[1]*light[1]+N[2]*light[2]; d=d<0?0:d; float hemi=.5f+.5f*N[1];
      float Vv[3]={eye[0]-P[0],eye[1]-P[1],eye[2]-P[2]}; l=sqrtf(Vv[0]*Vv[0]+Vv[1]*Vv[1]+Vv[2]*Vv[2])+1e-9f; float h[3]; float hl=0; for(int i=0;i<3;i++){h[i]=Vv[i]/l+light[i];hl+=h[i]*h[i];} hl=sqrtf(hl)+1e-9f;
      float nh=(N[0]*h[0]+N[1]*h[1]+N[2]*h[2])/hl; nh=nh<0?0:nh; float sp=.12f*powf(nh,24.f)*(d>0);
      float*o=out+3*(y*W+x);
      if(mode&8){ for(int i=0;i<3;i++) o[i]=col[i]; }
      else { o[0]=col[0]*(1.75f*d+.34f*hemi+.22f)+sp; o[1]=col[1]*(1.68f*d+.36f*hemi+.23f)+sp; o[2]=col[2]*(1.55f*d+.42f*hemi+.25f)+sp; }
    }
  }
}
/* triangle ids of an orthographic view (scr: x, y, depth, 1); front faces only when cull=1 */
void raster_id(int W,int H,int T,const int*ix,const float*scr,float*zb,int*ib,int cull){
  for(int t=0;t<T;t++){
    const float*A=scr+4*ix[3*t],*B=scr+4*ix[3*t+1],*C=scr+4*ix[3*t+2]; float ar=edge(A,B,C[0],C[1]); if(ar==0||(cull&&ar>0)) continue;
    int x0=(int)maxf(0,floorf(minf(A[0],minf(B[0],C[0])))),x1=(int)minf(W-1,ceilf(maxf(A[0],maxf(B[0],C[0]))));
    int y0=(int)maxf(0,floorf(minf(A[1],minf(B[1],C[1])))),y1=(int)minf(H-1,ceilf(maxf(A[1],maxf(B[1],C[1])))); float ia=1.f/ar;
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float w0=edge(B,C,x+.5f,y+.5f)*ia,w1=edge(C,A,x+.5f,y+.5f)*ia,w2=1-w0-w1; if(w0<0||w1<0||w2<0) continue;
      float z=w0*A[2]+w1*B[2]+w2*C[2]; float*zp=zb+y*W+x; if(z>=*zp) continue; *zp=z; ib[y*W+x]=t; }
  }
}
/* same, with a flag per triangle: 1 = alpha test (uv: T x 6, alpha map tw x th), 2 = two-sided */
void raster_ida(int W,int H,int T,const int*ix,const float*scr,float*zb,int*ib,const unsigned char*flag,const float*uv,int tw,int th,const unsigned char*al){
  for(int t=0;t<T;t++){
    const float*A=scr+4*ix[3*t],*B=scr+4*ix[3*t+1],*C=scr+4*ix[3*t+2]; float ar=edge(A,B,C[0],C[1]); if(ar==0||(!(flag[t]&2)&&ar>0)) continue; const float*q=uv+6*t;
    int x0=(int)maxf(0,floorf(minf(A[0],minf(B[0],C[0])))),x1=(int)minf(W-1,ceilf(maxf(A[0],maxf(B[0],C[0]))));
    int y0=(int)maxf(0,floorf(minf(A[1],minf(B[1],C[1])))),y1=(int)minf(H-1,ceilf(maxf(A[1],maxf(B[1],C[1])))); float ia=1.f/ar;
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float w0=edge(B,C,x+.5f,y+.5f)*ia,w1=edge(C,A,x+.5f,y+.5f)*ia,w2=1-w0-w1; if(w0<0||w1<0||w2<0) continue;
      float z=w0*A[2]+w1*B[2]+w2*C[2]; float*zp=zb+y*W+x; if(z>=*zp) continue;
      if(flag[t]&1){ int X=(int)((w0*q[0]+w1*q[2]+w2*q[4])*tw),Y=(int)((w0*q[1]+w1*q[3]+w2*q[5])*th); X=X<0?0:X>=tw?tw-1:X; Y=Y<0?0:Y>=th?th-1:Y; if(al[Y*tw+X]<110) continue; }
      *zp=z; ib[y*W+x]=t; }
  }
}
