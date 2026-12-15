import csv,sys,subprocess,tempfile,json
from pathlib import Path
from fontTools.ttLib import TTFont
styles=['Regular','SemiBold','Bold','Italic','Monospace']
old=Path(sys.argv[1]);new=Path('build/opentype')
bad=[];weights={}
with tempfile.TemporaryDirectory(dir='tests') as tmp:
 exe=Path(tmp)/'audit'
 subprocess.run(['clang++','-O3','-std=c++17','tests/integration/contours.cpp','-framework','CoreText','-framework','CoreGraphics','-framework','CoreFoundation','-o',str(exe)],check=True)
 for s in styles:
  data=[]
  for i,src in enumerate([old,new]):
   p=src/('NovaKingstonSans-'+s+'.otf');t=TTFont(p);cm=t.getBestCmap()
   dest=Path(tmp)/(s+str(i)+'.csv')
   subprocess.run([str(exe),str(p),str(dest)],check=True)
   with dest.open() as f:rows=[tuple(map(float,r)) for r in csv.reader(f)]
   data.append({cp:rows[t.getGlyphID(n)] for cp,n in cm.items()})
  a,b=data
  assert set(a)==set(b) and len(b)==46491
  assert sum(r[1]==0 for r in b.values())==17
  for c,r in b.items():
   if r[1:4]!=a[c][1:4] or r[3] or max(abs(r[j]-a[c][j]) for j in [4,5])>.01 or r[1] and r[6]<=0:bad.append((s,hex(c),a[c],r))
  weights[s]={c:r[6] for c,r in b.items()}
  print(s,len(b),'cumulative exceptions',len(bad),flush=True)
 for c,v in weights['Regular'].items():
  m=weights['SemiBold'][c];h=weights['Bold'][c]
  if m<.995*v or h<.995*m:bad.append(('weight',hex(c),v,m,h))
 print('total failures',len(bad),bad[:12])
 assert not bad
