from pathlib import Path
import json,hashlib,sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import ImageFont
from functools import lru_cache
phrase='The quick brown fox jumps over the lazy dog.'
proof=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1490 1570"><rect width="100%" height="100%" fill="#faf9f5"/>']
def label(x,y,t,size=20):
 proof.append(f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" fill="#006d66">{t}</text>')
label(46,55,'Nova Kingston Sans   /   1.0     •     Latin spacing',32)
label(46,107,'01    Base spacing (kerning disabled)')
label(760,107,'02    Optical spacing (kerning enabled)')
for i,(s,h) in enumerate(json.load(open('tests/fixtures/outlines.json')).items()):
 p=Path('build/opentype')/('NovaKingstonSans-'+s+'.otf')
 f=TTFont(p)
 assert hashlib.sha256(f.reader['CFF ']).hexdigest()==h
 cm=f.getBestCmap();rev={v:chr(k) for k,v in cm.items()};g=f.getGlyphSet()
 a=f['GPOS'].table
 assert a.FeatureList.FeatureRecord[0].FeatureTag=='kern'
 t,=a.LookupList.Lookup[0].SubTable
 pairs={}
 for j,l in enumerate(t.Coverage.glyphs):
  if t.Format==1:
   for v in t.PairSet[j].PairValueRecord:pairs[rev[l]+rev[v.SecondGlyph]]=v.Value1.XPlacement
  else:
   for r,b in t.ClassDef2.classDefs.items():
    v=t.Class1Record[t.ClassDef1.classDefs.get(l,0)].Class2Record[b].Value1.XAdvance
    if v:pairs[rev[l]+rev[r]]=v
 mono=s=='Monospace'
 assert t.ValueFormat1==(1 if mono else 4) and not t.ValueFormat2
 assert (pairs['br']>pairs['ro']>pairs['ow'] if mono else pairs['ro']<0)
 font=ImageFont.truetype(str(p),400,layout_engine=ImageFont.Layout.BASIC)
 @lru_cache(None)
 def rows(c):
  mask,(x,y)=font.getmask2(c,mode='L',anchor='ls')
  w,h=mask.size;d=bytes(mask);out={}
  for k in range(h):
   line=d[k*w:(k+1)*w]
   if line.strip(b'\0'):out[y+k]=(x+w-len(line.lstrip(b'\0')),x+len(line.rstrip(b'\0')))
  return out
 if mono:
  assert (pairs['br'],pairs['ro'],pairs['ow'])==(235,30,-180)
  for c in 'brown':
   assert g[cm[ord(c)]].width==1600
 if not mono:
  expected=json.loads(Path('tests/fixtures/capital-t.json').read_text())[s]
  for pair,value in expected.items():
   assert pairs.get(pair)==value,(s,pair,pairs.get(pair),value)
 gap=[]
 for (l,r),v in pairs.items():
  L,R=rows(l),rows(r)
  delta=(1600-v+min([0]+[t for k,t in pairs.items() if k[0]==r]) if mono else g[cm[ord(l)]].width+v)/5
  gap.extend((delta+R[y][0]-L[y][1],l+r) for y in L.keys()&R.keys())
  if mono:assert min(x for x,z in L.values())+v/5>=0 and max(z for x,z in L.values())+v/5<=320
 print(s,len(pairs),'minimum shared-row clearance at 400px',min(gap),'brown',[pairs.get(k,0) for k in ('br','ro','ow','wn')])
 assert min(gap)[0]>0
 Y=160+278*i
 label(46,Y,s,23)
 def draw(text,x,y,size,on):
  cursor=0
  for j,c in enumerate(text):
   n=cm[ord(c)];pen=SVGPathPen(g);g[n].draw(pen)
   v=pairs.get(text[j:j+2],0) if on else 0
   scale=size/2000
   proof.append(f'<path fill="#172835" transform="translate({x+(cursor+(v if mono else 0))*scale} {y}) scale({scale} {-scale})" d="{pen.getCommands()}"/>')
   cursor+=g[n].width+(0 if mono else v)
  return cursor
 for on,x in enumerate([46,760]):
  draw('brown',x,Y+115,140,on)
  draw('jumps   lazy   dog.',x,Y+174,43,on)
 before=draw(phrase,46,Y+231,37,True)
 assert (before==sum(g[cm[ord(c)]].width for c in phrase))==mono
if '--proof' in sys.argv:
 with open('tests/results/spacing.svg','x') as out:out.write(''.join(proof)+'</svg>')
