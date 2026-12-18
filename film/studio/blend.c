#include <stdint.h>
#include <math.h>
void over(uint8_t* d,uint8_t*s,int w,int h,int stride,int a){
for(int y=0;y<h;y++,d+=stride,s+=w*4){
for(int x=0;x<w;x++){
int k=(s[4*x+3]*a+128)>>8;if(!k)continue;
for(int j=0;j<3;j++){int b=x*3+j;d[b]=(d[b]*(255-k)+s[x*4+j]*k+127)/255;}
}}}
void glint(uint8_t*d,int w,int h,float X){
for(int y=0;y<h;y++,d+=w*3){
float x0=X+y*.31f;int a=fmax(0,x0-120),b=fmin(w,x0+120);
for(int x=a;x<b;x++){
uint8_t *p=d+3*x;
if(p[0]>160&&p[1]>99&&p[2]<123&&p[0]-p[2]>85&&p[1]-p[2]>43){
float f=1-fabsf(x-x0)/120;f*=f*.8f;p[0]+=(255-p[0])*f;p[1]+=(236-p[1])*f;p[2]+=(147-p[2])*f;
}}}}
