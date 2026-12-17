import json,sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
def tests(s):
 path='build/opentype/NovaKingstonSans-'+s+'.otf'
 f=TTFont(path);cm=f.getBestCmap();rev={v:chr(k) for k,v in cm.items()}
 t,=f['GPOS'].table.LookupList.Lookup[0].SubTable
 pairs={}
 for j,l in enumerate(t.Coverage.glyphs):
  if t.Format==1:
   for v in t.PairSet[j].PairValueRecord:pairs[rev[l]+rev[v.SecondGlyph]]=v.Value1.XPlacement
  else:
   for r,b in t.ClassDef2.classDefs.items():
    v=t.Class1Record[t.ClassDef1.classDefs.get(l,0)].Class2Record[b].Value1.XAdvance
    if v:pairs[rev[l]+rev[r]]=v
 font=hb.Font(hb.Face(open(path,"rb").read()))
 count=0
 for w in list(pairs)+'The quick brown fox jumps over the lazy dog. Kingston AVATAR Warsaw Toffee Build multiple filter ultra half love always style text edge cold brick crowd grown brow'.split():
  x=0;row=[]
  for j,c in enumerate(w):
   k=pairs.get(w[j:j+2],0)
   row.append((f.getGlyphID(cm[ord(c)]),x+(k if t.Format==1 else 0)))
   x+=f['hmtx'][cm[ord(c)]][0]+(k if t.Format==2 else 0)
  buf=hb.Buffer()
  buf.add_str(w)
  buf.guess_segment_properties()
  hb.shape(font,buf,{"kern":True})
  actual=[]
  advance=0
  for glyph,pos in zip(buf.glyph_infos,buf.glyph_positions):
   actual.append((glyph.codepoint,advance+pos.x_offset))
   advance+=pos.x_advance
  assert actual==row and x==advance,(s,w,row,actual,x,advance)
  count+=1
 print(s,count,"layout cases passed")
 return 0
sys.exit(max(tests(s) for s in json.load(open('tests/fixtures/outlines.json'))))
