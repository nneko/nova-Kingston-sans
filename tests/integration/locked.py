from pathlib import Path
import json,hashlib,sys
from fontTools.ttLib import TTFont
out={}
for s,h in json.load(open('tests/fixtures/outlines.json')).items():
 name='NovaKingstonSans-'+s+'.otf'
 p=Path('build/opentype')/name
 f=TTFont(p)
 assert hashlib.sha256(f.reader['CFF ']).hexdigest()==h
 if len(sys.argv)>1:
  old=TTFont(Path(sys.argv[1])/name)
  assert set(f.keys())-set(old.keys())=={'GPOS'}
  for k in old.reader.keys():
   a,b=old.reader[k],f.reader[k]
   if k=='head':a,b=a[:8]+a[12:],b[:8]+b[12:]
   if a!=b:print(s,k,'binary delta')
  assert f['hmtx'].metrics==old['hmtx'].metrics and f.getBestCmap()==old.getBestCmap()
  assert f.reader['GSUB']==old.reader['GSUB']
 out[s]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 print(s,'locked')
p=Path('tests/integration/family.json')
if p.exists():assert out==json.loads(p.read_text())
else:
 with p.open('x') as f:json.dump(out,f,indent=2)
