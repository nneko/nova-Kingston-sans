from pathlib import Path
import hashlib,tempfile,subprocess,shutil,sys,json,csv
root=Path.cwd()
for line in Path('resources/SHA256SUMS').read_text().splitlines():
 sig,name=line.split()
 assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sig
inputs={'Chiron':'chiron/ChironGoRoundTC-Regular','ChironBold':'chiron/ChironGoRoundTC-Bold','ChironSemiBold':'chiron/ChironGoRoundTC-SemiBold','Noto':'noto/NotoSans-Regular','Ubuntu':'ubuntu/Ubuntu-Regular','UbuntuBold':'ubuntu/Ubuntu-Bold','UbuntuItalic':'ubuntu/Ubuntu-Italic'}
with tempfile.TemporaryDirectory(dir='tests') as d:
 p=Path(d).resolve()
 (p/'aux').mkdir();(p/'source').mkdir()
 (p/'validation/widths').mkdir(parents=True)
 shutil.copyfile('source/manifest.csv',p/'source/manifest.csv')
 shutil.copyfile('tests/optical/analyze.py',p/'aux/analyze.py')
 subprocess.run(['clang++','-std=c++17','-O3','tests/optical/optical-width.cpp','-framework','CoreText','-framework','CoreGraphics','-framework','CoreFoundation','-o',str(p/'aux/optical-width')],check=True)
 subprocess.run([sys.executable,'-B','aux/analyze.py']+[k+'='+str(root/'resources'/(v+'.ttf')) for k,v in inputs.items()],cwd=p,check=True)
 for k in inputs:
  def rows(f):
   with open(f) as r:return {a[0]:a[1:] for a in list(csv.reader(r))[1:]}
  a=rows(p/'validation/widths'/(k+'.csv'));b=rows(root/'tests/fixtures/widths'/(k+'.csv'))
  print(k,'supplied',len(a),'historical',len(b),'exact rows',sum(a[i]==b[i] for i in a.keys()&b.keys()))
 if len(sys.argv)>1:
  out=Path(sys.argv[1]);out.mkdir()
  for k in inputs:shutil.copyfile(p/'validation/widths'/(k+'.csv'),out/(k+'.csv'))
