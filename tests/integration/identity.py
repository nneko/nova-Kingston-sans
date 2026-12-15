import hashlib,json,sys
from pathlib import Path
from fontTools.ttLib import TTFont
for s,target in json.load(open('tests/fixtures/charstrings.json')).items():
 f=TTFont('build/opentype/NovaKingstonSans-'+s+'.otf')
 c=f['CFF '].cff
 assert c.fontNames==['NovaKingstonSans-'+s] and c[0].FamilyName=='Nova Kingston Sans' and c[0].FullName=='Nova Kingston Sans '+s
 assert f['name'].getDebugName(16)==c[0].FamilyName and f['name'].getDebugName(6)==c.fontNames[0]
 h=hashlib.sha256()
 for n in f.getGlyphOrder():
  b=c[0].CharStrings[n].bytecode;h.update(len(b).to_bytes(4,'big'));h.update(b)
 assert target==h.hexdigest()
 if len(sys.argv)>1:
  old=TTFont(str(Path(sys.argv[1]))+'-'+s+'.otf')
  for k in old.reader.keys():
   if k not in ['name','CFF ','head']:assert f.reader[k]==old.reader[k],k
 print(s,len(f.getGlyphOrder()),'programs identical')
