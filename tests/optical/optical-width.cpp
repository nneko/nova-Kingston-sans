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
struct Event{double p;int sign;};
double quartile(vector<double>& x,double q){if(x.empty())return 0;sort(x.begin(),x.end());return x[(int)((x.size()-1)*q)];}
double chords(const Glyph &g,int axis,double low,double height,double*result){
 constexpr int N=32;
 vector<Event> rays[N];
 vector<double> lengths;double sum=0;
 auto ord=[&](P a){return axis?a.x:a.y;};
 for(auto&s:g.curves){
 double cut[4]={0,1};int n=2;
 auto add=[&](double r){if(r>0&&r<1)cut[n++]=r;};
 double a=3*ord(s.d),b=2*ord(s.c),c=ord(s.b);
 if(abs(a)<1e-8){if(abs(b)>1e-8)add(-c/b);}
 else if(b*b-4*a*c>0){double r=sqrt(b*b-4*a*c);add((-b+r)/(2*a));add((-b-r)/(2*a));}
 sort(cut,cut+n);
 for(int j=1;j<n;j++){
 double t0=cut[j-1],t1=cut[j],v0=ord(s.val(t0)),v1=ord(s.val(t1));bool up=v1>v0;
 int m=max(0,int(ceil((min(v0,v1)-low)*N/height-.5)));
 int last=min(N,int(ceil((max(v0,v1)-low)*N/height-.5)));
 for(int i=m;i<last;i++){
 double level=low+(i+.5)*height/N,left=t0,right=t1;
 double t=t0+(level-v0)*(t1-t0)/(v1-v0);
 if(a||b)for(int r=0;r<17;r++){double e=ord(s.val(t))-level;if(abs(e)<1e-6)break;if((e>0)==up)right=t;else left=t;double cand=t-e/ord(s.der(t));t=(cand>left&&cand<right)?cand:(left+right)/2;}
 P x=s.val(t);rays[i].push_back({axis?x.y:x.x,up?1:-1});
 }
 }
 }
 for(auto &events:rays){
 sort(events.begin(),events.end(),[](Event a,Event b){return a.p<b.p;});
 int winding=0;double start=0;
 for(auto e:events){if(!winding)start=e.p;winding+=e.sign;if(!winding&&e.p-start>.2){lengths.push_back(e.p-start);sum+=e.p-start;}}
 }
 result[0]=quartile(lengths,.25);result[1]=quartile(lengths,.50);return sum*height/N;
}
int main(int argc,char**argv){
 if(argc!=4)return 1;
 CGDataProviderRef provider=CGDataProviderCreateWithFilename(argv[1]);if(!provider)return 2;
 auto cg=CGFontCreateWithDataProvider(provider);if(!cg)return 3;
 auto face=CTFontCreateWithGraphicsFont(cg,1000,nullptr,nullptr);
 FILE* input=fopen(argv[2],"r"),*out=fopen(argv[3],"wx");if(!input||!out)return 4;
 unsigned cp,gid;fprintf(out,"code,width,height,area,perimeter,optical,density,v25,v50,h25,h50\n");
 while(fscanf(input,"%u %u",&cp,&gid)==2){
 CGPathRef path=CTFontCreatePathForGlyph(face,gid,nullptr);if(!path)continue;
 auto box=CGPathGetPathBoundingBox(path);Glyph g;CGPathApply(path,&g,proc);CGPathRelease(path);
 double w=box.size.width,h=box.size.height;if(!g.len||w<.001||h<.001)continue;
 double v[4];double av=chords(g,0,box.origin.y,h,v);double ah=chords(g,1,box.origin.x,w,v+2);
 double area=abs(g.area);fprintf(out,"%u,%.5f,%.5f,%.6f,%.6f,%.5f,%.6f,%.4f,%.4f,%.4f,%.4f\n",cp,w,h,area,g.len,2*area/g.len,(av+ah)/(2*w*h),v[0],v[1],v[2],v[3]);
 }
 fclose(out);CFRelease(face);CGFontRelease(cg);CGDataProviderRelease(provider);
}
