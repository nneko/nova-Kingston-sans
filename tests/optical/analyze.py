from pathlib import Path
from fontTools.ttLib import TTFont
import csv,subprocess,sys,concurrent.futures as cf
codes=set(int(r['Unicode'][2:],16) for r in csv.DictReader(open('source/manifest.csv')))
def run(j):
 name,file=j.split('=',1);f=TTFont(file,lazy=True);cm=f.getBestCmap()
 ids=Path('aux')/(name+'.gid')
 with ids.open('x') as g:
  for cp in sorted(codes&cm.keys()):print(cp,f.getGlyphID(cm[cp]),file=g)
 out=Path('validation/widths')/(name+'.csv')
 subprocess.run(['aux/optical-width',file,str(ids),str(out)],check=True)
 print(name,len(codes&cm.keys()),sum(1 for _ in out.open())-1,flush=True)
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(run,sys.argv[1:]))
