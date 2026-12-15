import re,base64,io
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from xml.etree import ElementTree as ET
s=Path('source/Specification.html').read_text()
assert 'id="system"' in s and '#system:checked~main' in s
fonts=re.findall('data:font/woff;base64,([A-Za-z0-9+/=]+)',s)
assert len(fonts)==2
for v,style in zip(fonts,['Regular','Bold']):
 f=TTFont(io.BytesIO(base64.b64decode(v)),checkChecksums=2)
 o=TTFont('build/opentype/NovaKingstonSans-'+style+'.otf')
 assert f['name'].getDebugName(6)==o['name'].getDebugName(6)
 def draw(t,c):
  p=RecordingPen();t.getGlyphSet()[t.getBestCmap()[ord(c)]].draw(p);return p.value
 for c in 'KingstonÉSsğś':assert draw(f,c)==draw(o,c)
 print(style,len(f.getBestCmap()),'embedded sample matches production')
for diagram in re.findall('<svg .*?</svg>',s,re.S):ET.fromstring(diagram)
