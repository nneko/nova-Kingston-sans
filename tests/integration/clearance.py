"""Check half-coverage pixels in all adjusted pairs and adjacent mono contexts."""
import json
from functools import lru_cache
from PIL import ImageFont
from fontTools.ttLib import TTFont
for s in json.load(open('tests/fixtures/outlines.json')):
 path='build/opentype/NovaKingstonSans-'+s+'.otf'
 f=TTFont(path);cm=f.getBestCmap();chars={v:chr(k) for k,v in cm.items()}
 t,=f['GPOS'].table.LookupList.Lookup[0].SubTable
 pairs={}
 for j,l in enumerate(t.Coverage.glyphs):
  if t.Format==1:
   for p in t.PairSet[j].PairValueRecord:pairs[chars[l]+chars[p.SecondGlyph]]=p.Value1.XPlacement
  else:
   for r,b in t.ClassDef2.classDefs.items():
    v=t.Class1Record[t.ClassDef1.classDefs.get(l,0)].Class2Record[b].Value1.XAdvance
    if v:pairs[chars[l]+chars[r]]=v
 for size in [16,24,32,48,64,96,160,400]:
  font=ImageFont.truetype(path,size,layout_engine=ImageFont.Layout.BASIC)
  @lru_cache(None)
  def profile(c):
   m,(x,y)=font.getmask2(c,mode='L',anchor='ls')
   w,h=m.size;d=bytes(m).translate(bytes(int(i>=128) for i in range(256)))
   result={}
   for k in range(h):
    z=d[k*w:(k+1)*w]
    if 1 in z:result[y+k]=(x+z.index(1),x+z.rindex(1)+1)
   return result
  checks=[]
  for (l,r),v in pairs.items():
   a=profile(l);b=profile(r)
   dx=f['hmtx'][cm[ord(l)]][0]
   offsets=[v] if t.Format==2 else [-v]+[q-v for k,q in pairs.items() if k[0]==r]
   for shift in offsets:
    sep=round((dx+shift)*size/2000)
    checks.append((min([sep+b[y][0]-a[y][1] for y in a.keys()&b.keys()] or [sep]),l+r))
  print(s,size,len(checks),min(checks),'overlaps',sum(a<0 for a,b in checks))
  assert min(checks)[0]>=0
