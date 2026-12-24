#include <math.h>
// uv: nt*3*2, idx: nt*3, attr: nv*k, out: H*W*k, mask
void ras(int nt,int k,int S,const float*uv,const int*idx,const float*at,float*out,unsigned char*mk){
 for(int t=0;t<nt;t++){const float*u=uv+t*6;double x0=u[0]*S,y0=u[1]*S,x1=u[2]*S,y1=u[3]*S,x2=u[4]*S,y2=u[5]*S;double d=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2);if(fabs(d)<1e-12)continue;
  int a=(int)floor(fmin(x0,fmin(x1,x2))-1),b=(int)ceil(fmax(x0,fmax(x1,x2))+1),c=(int)floor(fmin(y0,fmin(y1,y2))-1),e=(int)ceil(fmax(y0,fmax(y1,y2))+1);if(b-a>60||e-c>60)continue;
  for(int y=c<0?0:c;y<=e&&y<S;y++)for(int x=a<0?0:a;x<=b&&x<S;x++){double px=x+.5,py=y+.5;double l0=((y1-y2)*(px-x2)+(x2-x1)*(py-y2))/d,l1=((y2-y0)*(px-x2)+(x0-x2)*(py-y2))/d,l2=1-l0-l1;double m=fmin(l0,fmin(l1,l2));
   if(m<-1e-4)continue;long o=(long)y*S+x;mk[o]=1;const int*q=idx+t*3;for(int j=0;j<k;j++)out[o*k+j]=l0*at[(long)q[0]*k+j]+l1*at[(long)q[1]*k+j]+l2*at[(long)q[2]*k+j];}}}
void near3(int nt,int S,const float*uv,const int*idx,const unsigned char*id,unsigned char*out){ // id ближайшей вершины
 for(int t=0;t<nt;t++){const float*u=uv+t*6;double x0=u[0]*S,y0=u[1]*S,x1=u[2]*S,y1=u[3]*S,x2=u[4]*S,y2=u[5]*S;double d=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2);if(fabs(d)<1e-12)continue;
  int a=(int)floor(fmin(x0,fmin(x1,x2))-1),b=(int)ceil(fmax(x0,fmax(x1,x2))+1),c=(int)floor(fmin(y0,fmin(y1,y2))-1),e=(int)ceil(fmax(y0,fmax(y1,y2))+1);if(b-a>60||e-c>60)continue;
  for(int y=c<0?0:c;y<=e&&y<S;y++)for(int x=a<0?0:a;x<=b&&x<S;x++){double px=x+.5,py=y+.5;double l0=((y1-y2)*(px-x2)+(x2-x1)*(py-y2))/d,l1=((y2-y0)*(px-x2)+(x0-x2)*(py-y2))/d,l2=1-l0-l1;if(fmin(l0,fmin(l1,l2))<-1e-4)continue;
   const int*q=idx+t*3;out[(long)y*S+x]=id[l0>l1?(l0>l2?q[0]:q[2]):(l1>l2?q[1]:q[2])];}}}
