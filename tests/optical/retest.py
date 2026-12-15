"""Run the optical comparison without changing component sources or previous reports."""
import subprocess,sys,tempfile,shutil,csv,json
from pathlib import Path

root=Path.cwd();base=root/'build'
p=Path(tempfile.mkdtemp(prefix='optical-',dir=root/'tests'))
(p/'aux').mkdir();(p/'source').mkdir();(p/'validation/balance').mkdir(parents=True);(p/'validation/independent').mkdir()
shutil.copytree('tests/fixtures/widths',p/'validation/widths')
shutil.copyfile('source/manifest.csv',p/'source/manifest.csv')
for s in ['compare.py','independent.py','analyze.py','benchmark.zsh']:shutil.copyfile('tests/optical/'+s,p/'aux'/s)
(p/'builds').symlink_to(base/'opentype',target_is_directory=True)
subprocess.run(['clang++','-std=c++17','-O3','tests/optical/optical-width.cpp','-framework','CoreText','-framework','CoreGraphics','-framework','CoreFoundation','-o',str(p/'aux/optical-width')],check=True)
subprocess.run(['zsh','aux/benchmark.zsh'],cwd=p,check=True)
v=p/'validation'
styles=['Regular','SemiBold','Bold','Italic','Monospace']
ds=[]
for n in styles:
 with open(v/'balance'/(n+'-deviations.csv')) as f:ds.append({r['Unicode']:r for r in csv.DictReader(f)})
selected={}
with open('tests/fixtures/selection.csv') as f:
 for r in csv.DictReader(f):
  if r['Reason'] in ('No reference','Bold micro-contour','SemiBold micro-contour'):selected[r['Unicode']]=r['Reason']
def risk(k):return max(float(t[k]['Risk'] or 0) for t in ds)
for g,n in [('Latin',2),('Latin-Extended',2),('Greek',1),('Cyrillic',1),('Han',3),('Hangul',2),('Kana',1),('Punctuation',1),('Numerals',1),('Diacritics',1),('Block-Elements',1)]:
 keys=[k for k,r in ds[0].items() if r['Group']==g and k not in selected]
 for k in sorted(keys,key=risk,reverse=True)[:n]:selected[k]=g+' outlier'
for k in sorted(ds[0],key=lambda k:float(ds[0][k]['Risk'] or 0),reverse=True):
 if len(selected)>=24:break
 if k not in selected:selected[k]='High deviation'
with (v/'review-24.csv').open('x') as f:
 w=csv.writer(f);w.writerow(['Unicode','Glyph','Reason',*styles])
 for k,r in selected.items():w.writerow([k,chr(int(k[2:],16)),r,*[t[k]['Risk'] for t in ds]])
print(v)
