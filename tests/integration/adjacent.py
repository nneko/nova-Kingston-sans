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
 import string,sys
 from pathlib import Path
 changed=json.load(open('tests/fixtures/shoulders.json'))[s]
 cases=set()
 for l in changed:
  for r in string.ascii_letters+changed:
   cases.update([l+r,r+l])
 from collections import defaultdict
 follow=defaultdict(set)
 for k,v in pairs.items():follow[k[0]].add(v)
 for size in [16,24,32,48,64,96,160,400]:
  def check(path):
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
   for l,r in cases:
    v=pairs.get(l+r,0)
    a=profile(l);b=profile(r)
    dx=f['hmtx'][cm[ord(l)]][0]
    offsets=[v] if t.Format==2 else [-v]+[q-v for q in sorted(follow[r])]
    for shift in offsets:
     sep=round((dx+shift)*size/2000)
     checks.append((min([sep+b[y][0]-a[y][1] for y in a.keys()&b.keys()] or [sep]),l+r))
   return checks
  before=check(str(Path(sys.argv[1])/Path(path).name))
  after=check(path)
  new=[(d,k) for (x,j),(d,k) in zip(before,after) if d<0 and d<x]
  print(s,size,len(after),'new or worsened overlaps',len(new),new[:5],flush=True)
  assert not new
