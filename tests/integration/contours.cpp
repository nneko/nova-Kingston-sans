#include <CoreText/CoreText.h>
#include <CoreGraphics/CoreGraphics.h>
#include <cstdio>
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstring>
using namespace std;
struct P{double x,y;P operator+(P b)const{return{x+b.x,y+b.y};} P operator-(P b)const{return{x-b.x,y-b.y};} P operator*(double s)const{return{x*s,y*s};} double length()const{return hypot(x,y);}};
inline double cross(P a,P b){return a.x*b.y-a.y*b.x;}
struct Seg{P a,b,c,d;P val(double t)const{return a+(b+(c+d*t)*t)*t;}P der(double t)const{return b+(c*2+d*(3*t))*t;}};
struct Glyph{
 P prev{},start{};double area=0,len=0;vector<Seg> curves;
 void segment(P b,P c,P d,int n){
 P a=prev;prev=d;
 Seg s=n==1?Seg{a,d-a,{},{}}:n==2?Seg{a,(b-a)*2,a-b*2+d,{}}:Seg{a,(b-a)*3,(a-b*2+c)*3,d-c*3+b*3-a};
 if(n==1){area+=cross(a,d)/2;len+=(d-a).length();}
 else {
 static double pos[]={.046910077,.230765345,.5,.769234655,.953089923},wt[]={.118463443,.239314335,.284444444,.239314335,.118463443};
 for(int i=0;i<5;i++){P v=s.val(pos[i]),u=s.der(pos[i]);area+=.5*cross(v,u)*wt[i];len+=wt[i]*u.length();}
 }
 curves.push_back(s);
 }
};
void proc(void* data,const CGPathElement* el){
 auto& g=*(Glyph*)data;
 auto pt=[&](int i){return P{el->points[i].x,el->points[i].y};};
 switch(int(el->type)){case 0:g.prev=g.start=pt(0);break;case 1:g.segment({}, {},pt(0),1);break;case 2:g.segment(pt(0),{},pt(1),2);break;case 3:g.segment(pt(0),pt(1),pt(2),3);break;case 4:if((g.prev-g.start).length()>1e-6)g.segment({},{},g.start,1);}
}
#include <cassert>
struct Audit {Glyph g;double prev=0;int loops=0,holes=0,invalid=0,opens=0;};
void inspect(void *ptr,const CGPathElement* el){
 auto &a=*(Audit*)ptr;
 if(el->type==kCGPathElementMoveToPoint){a.prev=a.g.area;a.opens++;}
 proc(&a.g,el);
 if(el->type==kCGPathElementCloseSubpath){
  double area=a.g.area-a.prev;a.loops++;a.opens--;
  if(area>0)a.holes++;
  if(abs(area)<1e-8)a.invalid++;
 }
}
int main(int argc,char**argv){
 assert(argc==3);
 auto provider=CGDataProviderCreateWithFilename(argv[1]);assert(provider);
 auto face=CGFontCreateWithDataProvider(provider);assert(face);
 auto ct=CTFontCreateWithGraphicsFont(face,2000,nullptr,nullptr);assert(ct);
 auto n=CTFontGetGlyphCount(ct);assert(n==46492);
 FILE*out=fopen(argv[2],"wx");assert(out);
 for(int i=0;i<n;i++){
  auto p=CTFontCreatePathForGlyph(ct,i,nullptr);Audit a;double bottom=0,top=0;
  if(p){CGPathApply(p,&a,inspect);if(a.loops){auto box=CGPathGetPathBoundingBox(p);bottom=CGRectGetMinY(box);top=CGRectGetMaxY(box);}CGPathRelease(p);}
  fprintf(out,"%d,%d,%d,%d,%.6f,%.6f,%.6f\n",i,a.loops,a.holes,a.invalid+abs(a.opens),bottom,top,abs(a.g.area));
 }
 fclose(out);CFRelease(ct);CGFontRelease(face);CGDataProviderRelease(provider);
}
