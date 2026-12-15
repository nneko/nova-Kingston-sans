from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.feaLib.builder import addOpenTypeFeatures
import sys
style=sys.argv[1]
src=Path('source')/style
f=TTFont(recalcBBoxes=False,recalcTimestamp=False)
f.importXML(str(src/'metadata.ttx'))
f['CFF ']=DefaultTable('CFF ')
f['CFF '].data=(src/'approved.cff').read_bytes()
addOpenTypeFeatures(f,str(src/'spacing.fea'),tables=['GPOS'])
p=Path('build/opentype')/('NovaKingstonSans-'+style+'.otf')
p.parent.mkdir(parents=True,exist_ok=True)
with p.open('xb') as out:f.save(out)
print(style,len(f.getBestCmap()))
