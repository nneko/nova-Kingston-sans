from pathlib import Path
from fontTools.ttLib import TTFont
import shutil
root=Path('build')
web=root/'woff'
web.mkdir(exist_ok=True)
for folder,readme in [(root/'opentype','README.txt'),(web,'web.txt')]:
 shutil.copyfile('LICENSE',folder/'OFL.txt')
 shutil.copyfile('resources/'+readme,folder/'README.txt')
for src in sorted((root/'opentype').glob('*.otf')):
 dst=web/(src.stem+'.woff')
 if not dst.exists():
  f=TTFont(src,lazy=True,recalcTimestamp=False,recalcBBoxes=False)
  f.flavor='woff'
  with dst.open('xb') as o:f.save(o,reorderTables=False)
