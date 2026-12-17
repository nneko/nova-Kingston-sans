import re,base64,io
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from xml.etree import ElementTree as ET
s=Path('docs/Specification.html').read_text()
assert 'id="system"' in s and '#system:checked~main' in s
fonts=re.findall('data:font/woff;base64,([A-Za-z0-9+/=]+)',s)
assert len(fonts)==5
for v,style in zip(fonts,['Regular','Bold','SemiBold','Italic','Monospace']):
 f=TTFont(io.BytesIO(base64.b64decode(v)),checkChecksums=2)
 o=TTFont('build/opentype/NovaKingstonSans-'+style+'.otf')
 assert f['name'].getDebugName(6)==o['name'].getDebugName(6)
 def draw(t,c):
  p=RecordingPen();t.getGlyphSet()[t.getBestCmap()[ord(c)]].draw(p);return p.value
 for c in 'KingstonÉSsğś#$47':assert draw(f,c)==draw(o,c)
 print(style,len(f.getBestCmap()),'embedded sample matches production')
for diagram in re.findall('<svg .*?</svg>',s,re.S):ET.fromstring(diagram)

assert 'href="#paragraphs"' in s and s.count('id="paragraphs"')==1
assert 'tests/results/paragraphs.html' not in s
samples=re.findall(r'<p class="reading ([a-z]+)">(.*?)</p>',s)
assert [k for k,t in samples]==['regular','semibold','bold','italic','mono']
assert len({t for k,t in samples})==1

assert '../tests/results/' not in s
for target in re.findall(r'href="#([^"]+)"',s):
 assert s.count('id="'+target+'"')==1,target

header=s.split('<header>',1)[1].split('</svg>',1)[0]
assert header.count('stroke="#cc5b32"')==10
assert '#cc5b32' not in Path('docs/banner.svg').read_text()
