import json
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
import sys,unicodedata as U,xml.etree.ElementTree as ET
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen,replayRecording
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.perimeterPen import PerimeterPen
from fontTools.svgLib.path import parse_path
import pathops
def outline(f,n):
 p=RecordingPen();f.getGlyphSet()[n].draw(p);return p
def measure(p):
 a=AreaPen(None);q=PerimeterPen(None);p.replay(a);p.replay(q)
 return abs(a.value),abs(2*a.value/q.value)
weights=[]
for s in ['Regular','SemiBold','Bold','Italic','Monospace']:
 name='NovaKingstonSans-'+s+'.otf'
 f=TTFont(Path('build/opentype')/name);old=TTFont(Path(sys.argv[1])/name)
 cm=f.getBestCmap()
 assert cm==old.getBestCmap() and f.getGlyphOrder()==old.getGlyphOrder()
 for k in old.reader.keys():
  if k=='GPOS':
   prior=pairs(old)
   kdelta=dict(Regular=-120,SemiBold=-106,Bold=-101,Italic=-120,Monospace=50)[s]
   updates={'to':kdelta} if s=='Monospace' else {'to':kdelta,'tǫ':kdelta}
   updates.update(json.loads(Path('tests/fixtures/rounded-pairs.json').read_text()).get(s,{}))
   if s=='Monospace':
    assert prior['br']==90 and prior['ow']==-45
    prior={**prior,'br':235,'ow':-180}
   assert not prior.keys() & updates.keys()
   assert pairs(f)=={**prior, **updates, **json.loads(Path('tests/fixtures/capital-t.json').read_text()).get(s,{})}
  elif k not in ['CFF ','head']:assert old.reader[k]==f.reader[k],k
 a,b=[t['CFF '].cff[0].CharStrings for t in (old,f)]
 changed={n for n in f.getGlyphOrder() if a[n].bytecode!=b[n].bytecode}
 expected=set(map(ord,'nñńņňŉƞǹȵṅṇṉrŕŗřȑȓɍṛṟ'))
 expected.update(map(ord,json.loads(Path('tests/fixtures/svg-edits.json').read_text())[s]))
 assert changed=={cm[cp] for cp in expected}
 sources={}
 for file in (Path('source')/s).glob('*.svg'):
  for g in ET.parse(file).iter():
   if len(g) and g.get('id','').startswith('glyph-'):sources[int(g.get('id')[6:],16)]=g[0].get('d')
 for cp in sorted(expected|set(map(ord,'sStlnra'))):
  p=outline(f,cm[cp]);q=RecordingPen();parse_path(sources[cp],q)
  area,w=measure(p);assert abs(area-measure(q)[0])/area<.0001
  path=pathops.Path();p.replay(path.getPen());simple=pathops.simplify(path)
  assert len(simple)==len(path) and abs(simple.area-path.area)<1,(s,cp)
  if cp in expected:
   delta=100*(area/measure(outline(old,cm[cp]))[0]-1)
   print(s,'U+%04X'%cp,chr(cp),'ink delta %.4f%%'%delta)
 row=[round(measure(outline(f,cm[ord(c)]))[1],2) for c in 'sStlnra']
 weights.append(row);print(s,len(changed),'changed, equivalent width 2A/P for s S t l n r a',row)
assert all(a<b<c for a,b,c in zip(*weights[:3]))
