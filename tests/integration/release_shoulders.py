from height_rules import guides
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import ImageFont
def pairs(f):
 rev={n:chr(cp) for cp,n in f.getBestCmap().items()}
 t,=f['GPOS'].table.LookupList.Lookup[0].SubTable
 res={}
 for i,n in enumerate(t.Coverage.glyphs):
  if t.Format==1:
   for p in t.PairSet[i].PairValueRecord:res[rev[n]+rev[p.SecondGlyph]]=p.Value1.XPlacement
  else:
   for r,b in t.ClassDef2.classDefs.items():
    v=t.Class1Record[t.ClassDef1.classDefs.get(n,0)].Class2Record[b].Value1.XAdvance
    if v:res[rev[n]+rev[r]]=v
 return res
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen,replayRecording
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.areaPen import AreaPen
from pathlib import Path
import pathops,json,sys,csv,math
def parts(g,n):
 pen=RecordingPen();g[n].draw(pen);result=[]
 for op,v in pen.value:
  if op=='moveTo':result.append([])
  result[-1].append((op,v))
 return result
def measure(c):
 b=BoundsPen(None);replayRecording(c,b);p=AreaPen(None);replayRecording(c,p)
 return b.bounds,p.value
def shape(d):
 p=pathops.Path()
 for c in d:replayRecording(c,p.getPen())
 return p
def delta(a,b):return max(abs(u-v) for u,v in zip(a,b))
def stems(d,s):
 k=math.tan(math.radians(10)) if s=='Italic' else 0
 for c in d:
  p=c[0][1][0]
  for op,pts in c[1:]:
   if not pts:continue
   q=pts[-1];x=p[0]-k*p[1];X=q[0]-k*q[1]
   if op=='lineTo' and abs(p[1]-q[1])>250 and abs(x-X)<.02:yield (x,(p[1]+q[1])/2)
   p=q
for s,changed in json.load(open('tests/fixtures/shoulders.json')).items():
 filename='NovaKingstonSans-'+s+'.otf'
 a=TTFont(Path(sys.argv[1])/filename);b=TTFont(Path('build/opentype')/filename)
 assert a.getBestCmap()==b.getBestCmap() and a.getGlyphOrder()==b.getGlyphOrder()
 for tag in a.reader.keys():
  if tag=='GPOS':
   prior=pairs(a)
   kdelta=dict(Regular=-120,SemiBold=-106,Bold=-101,Italic=-120,Monospace=50)[s]
   updates={'to':kdelta} if s=='Monospace' else {'to':kdelta,'tǫ':kdelta}
   updates.update(json.loads(Path('tests/fixtures/rounded-pairs.json').read_text()).get(s,{}))
   if s=='Monospace':
    assert prior['br']==90 and prior['ow']==-45
    prior={**prior,'br':235,'ow':-180}
   assert not prior.keys() & updates.keys()
   assert pairs(b)=={**prior, **updates, **json.loads(Path('tests/fixtures/capital-t.json').read_text()).get(s,{})}
  elif tag not in ('CFF ','head'):assert a.reader[tag]==b.reader[tag],tag
 cm=b.getBestCmap();A,B=[t['CFF '].cff[0].CharStrings for t in (a,b)]
 assert {n for n in a.getGlyphOrder() if A[n].bytecode!=B[n].bytecode}=={cm[ord(c)] for c in changed+json.loads(Path('tests/fixtures/svg-edits.json').read_text())[s]}
 ag,bg=a.getGlyphSet(),b.getGlyphSet();deviations=[];walls=0
 for c in changed:
  n=cm[ord(c)];before,after=parts(ag,n),parts(bg,n);p=shape(after);q=pathops.simplify(p)
  assert len(before)==len(after)==len(q) and abs(p.area-q.area)<1,(s,c)
  for old,new in zip(before,after):
   u,w=measure(old);v,z=measure(new)
   assert w*z>0 and delta(guides(ord(c),u[1::2]) if u[3]>210 and u[1]<850 else u[1::2],v[1::2])<.01,(s,c,u,v)
   if w>0:assert abs(w-z)<1,(s,c,w,z)
  for x,y in stems(before,s):
   k=math.tan(math.radians(10)) if s=='Italic' else 0
   X=[]
   for part in after:
    p=part[0][1][0]
    for op,pts in part[1:]:
     if op=="closePath":op,pts="lineTo",part[0][1]
     if not pts:continue
     q=pts[-1]
     if op=='lineTo' and min(p[1],q[1])<y<max(p[1],q[1]):X.append(p[0]+(q[0]-p[0])*(y-p[1])/(q[1]-p[1])-y*k)
     p=q
   assert X and min(abs(t-x) for t in X)<.025,(s,c,x,y,X)
   walls+=1
 print(s,len(changed),'changed,',walls,'stem edges checked, counters and baseline preserved',flush=True)
