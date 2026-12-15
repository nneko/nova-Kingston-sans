"""Measure and compare directly from the bundled fonts. Run at project root."""
from pathlib import Path
import hashlib,tempfile,subprocess,shutil,sys,json
root=Path.cwd()
for line in Path('resources/SHA256SUMS').read_text().splitlines():
 sig,name=line.split()
 assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sig
out=Path(sys.argv[1]).resolve();out.mkdir()
inputs={'Chiron':'chiron/ChironGoRoundTC-Regular','ChironBold':'chiron/ChironGoRoundTC-Bold','ChironSemiBold':'chiron/ChironGoRoundTC-SemiBold','Noto':'noto/NotoSans-Regular','NotoBold':'noto/NotoSans-Bold','NotoItalic':'noto/NotoSans-Italic','Ubuntu':'ubuntu/Ubuntu-Regular','UbuntuBold':'ubuntu/Ubuntu-Bold','UbuntuItalic':'ubuntu/Ubuntu-Italic'}
inputs.update({'NotoCJK':'noto-cjk-tc/NotoSansCJKtc-Regular','NotoCJKBold':'noto-cjk-tc/NotoSansCJKtc-Bold','NotoMath':'noto-math/NotoSansMath-Regular','NotoSymbols':'noto-symbols-2/NotoSansSymbols2-Regular','UbuntuMono':'ubuntu-mono/UbuntuMono-Regular'})
sets={'Regular':'Chiron Noto NotoCJK Ubuntu','SemiBold':'ChironSemiBold NotoCJKBold UbuntuBold Noto','Bold':'ChironBold NotoCJKBold UbuntuBold Noto','Italic':'Chiron Noto NotoCJK UbuntuItalic','Monospace':'Chiron Noto NotoCJK UbuntuMono'}
sets={s:v+' NotoMath NotoSymbols' for s,v in sets.items()}
with tempfile.TemporaryDirectory(dir='tests') as d:
 p=Path(d).resolve()
 for name in ['aux','source','validation/balance','validation/widths']:(p/name).mkdir(parents=True)
 shutil.copyfile('source/manifest.csv',p/'source/manifest.csv')
 shutil.copyfile('tests/optical/analyze.py',p/'aux/analyze.py')
 subprocess.run(['clang++','-std=c++17','-O3','tests/optical/optical-width.cpp','-framework','CoreText','-framework','CoreGraphics','-framework','CoreFoundation','-o',str(p/'aux/optical-width')],check=True)
 args=[k+'='+str(root/'resources'/(v+('.otf' if k.startswith('NotoCJK') else '.ttf'))) for k,v in inputs.items()]
 args.extend(k+'='+str(root/'build/opentype'/('NovaKingstonSans-'+k+'.otf')) for k in sets)
 subprocess.run([sys.executable,'-B','aux/analyze.py',*args],cwd=p,check=True)
 for s,refs in sets.items():
  subprocess.run([sys.executable,'-B',str(root/'tests/optical/compare.py'),s,*refs.split()],cwd=p,check=True,stdout=subprocess.DEVNULL)
  print(s,json.loads((p/'validation/balance'/(s+'-summary.json')).read_text())['ALL'])
 shutil.copytree(p/'validation/balance',out/'balance')

 for k in inputs:
  def rows(path):
   import csv
   with path.open() as f:return {r[0]:r[1:] for r in list(csv.reader(f))[1:]}
  old=root/'tests/fixtures/widths'/(k+'.csv')
  if old.exists():
   a=rows(old);b=rows(p/'validation/widths'/(k+'.csv'))
   print(k,len(a),len(b),sum(a[i]==b[i] for i in a.keys()&b.keys()),'historical / current / identical')
