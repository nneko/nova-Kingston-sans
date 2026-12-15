from pathlib import Path
import csv,math,statistics as st,collections,sys,json
dest=Path('validation')
def load(name):
 with open(dest/'widths'/(name+'.csv')) as f:return {int(r[0]):tuple(map(float,r[1:])) for r in list(csv.reader(f))[1:]}
def group(k):
 if k.startswith('CJK-Han'):return 'Han'
 if k.startswith('Korean-Hangul'):return 'Hangul'
 if k in ['Latin','Latin-Extended','Greek','Cyrillic','Numerals']:return k
 if 'Kana' in k or 'Katakana' in k or 'Hiragana' in k:return 'Kana'
 return k
groups={int(r['Unicode'][2:],16):group(r['Batch']) for r in csv.DictReader(open('source/manifest.csv'))}
src=sys.argv[1]
refs=sys.argv[2:]
model=load(src);maps={n:load(n) for n in refs}
def score(v):
 # Lower quartiles reduce long runs through bowls, serifs and junctions.
 w,h,area,per,eq,coverage,vq,vm,hq,hm=v
 return [max(.01,x) for x in (vq,hq,coverage,eq)]
def med(xs):return st.median(xs)
bygrp=collections.defaultdict(list)
for i in model:bygrp[groups[i]].append(i)
rows=[];families=[];medians={}
for g,codes in bygrp.items():
 ref={n:{i:score(d[i]) for i in codes if i in d} for n,d in maps.items()}
 nv={i:score(model[i]) for i in codes}
 ratios={}
 for n,d in ref.items():
  if not d:continue
  pairs={i:[math.log(a/b) for a,b in zip(nv[i],v)] for i,v in d.items()}
  centers=list(map(med,zip(*pairs.values())))
  mad=[med([abs(v[j]-centers[j]) for v in pairs.values()]) for j in range(4)]
  families.append([g,n,len(d),*[round(math.exp(x),5) for x in centers],*[round(math.exp(x),5) for x in mad]])
  ratios[n]={i:[v[j]-centers[j] for j in range(4)] for i,v in pairs.items()}
 # First available Noto represents one vote per family.
 for i,v in nv.items():
  picked={}
  for n,d in ratios.items():
   if i in d:picked.setdefault('Noto' if n.startswith('Noto') else n,d[i])
  if not picked:
   rows.append([f'U+{i:04X}',g,'',0,'no reference','','','','',None]);continue
  delta=[med(x) for x in zip(*picked.values())]
  weighted=.27*delta[0]+.23*delta[1]+.32*delta[2]+.18*delta[3]
  risk=.55*abs(weighted)+.45*sum(abs(a)*b for a,b in zip(delta,[.27,.23,.32,.18]))
  rows.append([f'U+{i:04X}',g,' '.join(picked),len(picked),'sparse' if len(codes)<10 else 'scored',*[round(math.exp(x),5) for x in delta],round(risk,5)])
for name,header,data in [('deviations',['Unicode','Group','References','Families','Coverage','V25 normalized','H25 normalized','Density normalized','2A/P normalized','Risk'],rows),('cohorts',['Group','Reference','Pairs','V25 ratio','H25 ratio','Density ratio','2A/P ratio','V spread','H spread','Density spread','2A/P spread'],families)]:
 with open(dest/'independent'/(src+'-'+name+'.csv'),'x') as f:w=csv.writer(f);w.writerow(header);w.writerows(data)
def pct(xs,q):return sorted(xs)[round((len(xs)-1)*q)]
summary={}
for g in ['ALL','Latin','Latin-Extended','Greek','Cyrillic','Han','Hangul','Kana','Numerals']:
 rs=[r for r in rows if (r[1]==g or g=='ALL') and r[-1] is not None]
 if rs:summary[g]=[len(rs),*[pct([x[-1] for x in rs],p) for p in [.5,.9,.95,.99]]]
with open(dest/'independent'/(src+'-summary.json'),'x') as f:json.dump(summary,f,indent=2)
print(src,summary,collections.Counter(r[3] for r in rows))
