import platform,sys,hashlib,json
from pathlib import Path
from PIL import ImageFont, features
from fontTools.ttLib import TTFont
host=platform.system()
arch={'arm64':'aarch64','AMD64':'x86_64'}.get(platform.machine(),platform.machine())
native=host=='Linux' and arch in ('aarch64','x86_64')
if not native and sys.argv[1:]!=['--local']:sys.exit('Native Linux required')
root=Path(__file__).resolve().parent
blank={0,13,32,0x3000,0x34f,0x2002,0x2003,0x2007,0x2008,0x2009,0x200a,0x200b,0x115f,0x1160,0x3164,0xffa0,160}
report=dict(host=host,arch=arch,freetype=features.version('freetype2'),fonts={})
for style,sha in json.loads((root/'family.json').read_text()).items():
 name='NovaKingstonSans-'+style+'.otf'
 p=root/name
 if not p.exists():p=root.parents[1]/'build/opentype'/name
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha['sha256']
 with TTFont(p) as t:cm=t.getBestCmap()
 assert len(cm)==46491 and blank<=cm.keys()
 failures=[]
 for size in [16,32,64]:
  f=ImageFont.truetype(str(p),size,layout_engine=ImageFont.Layout.BASIC)
  assert f.getlength('\u2008')==f.getlength('.') and f.getlength('\u2007')==f.getlength('0')
  for cp in cm:
   if cp==0:continue
   ink=f.getmask(chr(cp),mode='L').getbbox() is not None
   if ink==(cp in blank):failures.append([size,hex(cp)])
  if native:
   assert features.check('raqm'),'Linux Pillow with RAQM required'
   h=ImageFont.truetype(str(p),size,layout_engine=ImageFont.Layout.RAQM)
   for text in ['H E Q R f d e é','0123456789','ΩЯ','薏鈭','가','あ','—…']:
    assert all(ord(x) in cm for x in text),text
    assert h.getmask(text,mode='L').getbbox() and h.getlength(text)>0
 print(style,len(failures),failures[:6],flush=True)
 report['fonts'][style]=dict(sha256=sha['sha256'],failures=failures)
print(json.dumps(report))
if any(r['failures'] for r in report['fonts'].values()):sys.exit(1)
