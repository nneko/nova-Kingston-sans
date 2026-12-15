import json,subprocess,sys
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
 rows=[]
 for w in list(pairs)+'The quick brown fox jumps over the lazy dog. Kingston AVATAR Warsaw Toffee'.split():
  x=0;row=[w]
  for j,c in enumerate(w):
   k=pairs.get(w[j:j+2],0)
   row.append(str(x+(k if t.Format==1 else 0)))
   x+=f['hmtx'][cm[ord(c)]][0]+(k if t.Format==2 else 0)
  rows.append(' '.join(row))
 return subprocess.run([sys.argv[1],path],input='\n'.join(rows)+'\n',text=True).returncode
sys.exit(max(tests(s) for s in json.load(open('tests/fixtures/outlines.json'))))
