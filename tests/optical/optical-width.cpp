#include <cstdlib>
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
// Include interior extrema of both quadratic and cubic Beziers.
struct Bounds {
 double lo=INFINITY, hi=-INFINITY;
 void include(double x){lo=min(lo,x); hi=max(hi,x);}
 void add(double p,double b,double c,double d){
  auto eval=[&](double t){if(t>=0 && t<=1)include(p+t*(b+t*(c+t*d)));};
  eval(0);eval(1);
  if(d==0){if(c!=0)eval(-b/(2*c));return;}
  double disc=c*c-3*d*b;
  if(disc>=0){eval((-c+sqrt(disc))/(3*d));eval((-c-sqrt(disc))/(3*d));}
 }
};
double read_number(){
 double n;
 if(fread(&n,sizeof n,1,stdin)!=1 || !isfinite(n))exit(2);
 return n;
}
int main(int argc,char**argv){
 if(argc!=3)return 1;
 bool audit=atoi(argv[1])==2000;
 double scale=atof(argv[1])/atof(argv[2]);
 auto point=[&](){return P{read_number()*scale,read_number()*scale};};
 if(!audit)puts("code,width,height,area,perimeter,optical,density,v25,v50,h25,h50");
 double code;
 while(fread(&code,sizeof code,1,stdin)==1){
  Glyph g;int loops=0,holes=0,invalid=0;double before=0;bool open=false;
  for(;;){
   int op=int(read_number());
   if(op==-1)break;
   if((op==0)==open)return 3;
   if(op==0){open=true;before=g.area;g.prev=g.start=point();}
   else if(op==1)g.segment({},{},point(),1);
   else if(op==2){P b=point();g.segment(b,{},point(),2);}
   else if(op==3){P b=point();P c=point();g.segment(b,c,point(),3);}
   else if(op==4){
    if((g.prev-g.start).length()>1e-6)g.segment({},{},g.start,1);
    open=false;loops++;holes+=g.area>before;invalid+=abs(g.area-before)<1e-8;
   }else return 4;
  }
  if(open)return 5;
  Bounds x,y;
  for(auto &s:g.curves){
   x.add(s.a.x,s.b.x,s.c.x,s.d.x);
   y.add(s.a.y,s.b.y,s.c.y,s.d.y);
  }
  double area=abs(g.area);
  if(audit){
   printf("%d,%d,%d,%d,%.6f,%.6f,%.6f\n",int(code),loops,holes,invalid,loops?y.lo:0,loops?y.hi:0,area);
   continue;
  }
  double w=x.hi-x.lo,h=y.hi-y.lo;
  if(!g.len||w<.001||h<.001)continue;
  double v[4];double av=chords(g,0,y.lo,h,v);double ah=chords(g,1,x.lo,w,v+2);
  printf("%u,%.5f,%.5f,%.6f,%.6f,%.5f,%.6f,%.4f,%.4f,%.4f,%.4f\n",unsigned(code),w,h,area,g.len,2*area/g.len,(av+ah)/(2*w*h),v[0],v[1],v[2],v[3]);
 }
 return ferror(stdin)||fflush(stdout)!=0;
}
