from pathlib import Path
import sys,io,base64,html
from fontTools.ttLib import TTFont
from fontTools import subset
styles=['Regular','SemiBold','Bold','Italic','Monospace']
paragraphs=[
'By half past six, the first bus had pulled up beside the bakery. A boy in a blue shirt balanced a paper bag on his knee. When the driver called out the next stop, he folded the top of the bag and hopped down.',
'Rain drummed on the roof of the print shop in Kingston. Inside, Nadine and Philip pinned up the proofs, stepped back and squinted. The headline looked right. One quiet line at the bottom still needed room to breathe.',
'À Québec, bientôt, père, niño, naïve, déjà vu. ΑΘΗΝΑ ΚΑΙ ΚΡΗΤΗ. Нина пишет письмо. 14 June · 09:15 · Room 104.']
samples=['nra   ng   rn   nr   an','ñ ń ņ ň ǹ ṅ ṇ ṉ   ŕ ŗ ř ȑ ȓ ṛ ṟ','Kingston   Orange Street']
css=[];sections=[]
for i,s in enumerate(styles):
 cards=[]
 for j,d in enumerate([Path(sys.argv[1]),Path('build/opentype')]):
  f=TTFont(d/('NovaKingstonSans-'+s+'.otf'),recalcTimestamp=False)
  opt=subset.Options();opt.layout_features=['*'];opt.name_IDs=['*']
  sub=subset.Subsetter(options=opt)
  text=' '.join(samples+paragraphs)
  missing=set(map(ord,text))-set(f.getBestCmap())
  assert not missing,missing
  sub.populate(text=text);sub.subset(f);f.flavor='woff'
  buf=io.BytesIO();f.save(buf);tag='face%d%d'%(i,j)
  css.append('@font-face{font-family:'+tag+';src:url(data:font/woff;base64,'+base64.b64encode(buf.getvalue()).decode()+') format("woff")}')
  cards.append('<article><strong>'+['Previous','Nova Kingston Sans 1.0'][j]+'</strong><div style="font-family:'+tag+'">'+''.join('<div class="sample">'+html.escape(x)+'</div>' for x in samples)+''.join('<p>'+html.escape(x)+'</p>' for x in paragraphs)+'</div></article>')
 sections.append('<h2>'+s+'</h2><section>'+''.join(cards)+'</section>')
with open(sys.argv[2],'x') as out:
 out.write('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nova Kingston Sans 1.0 · Reading proof</title><style>'''+''.join(css)+'''body{margin:4% auto;max-width:1450px;padding:0 3%;background:#f6f7ef;color:#103741;font:16px system-ui;--size:20px}section{display:grid;grid-template-columns:1fr 1fr;gap:18px}article{background:white;padding:5%;min-width:0;overflow-wrap:anywhere}strong{display:block;margin-bottom:26px;color:#006b61}p{font-size:var(--size);line-height:1.65;font-kerning:normal}.sample{font-size:clamp(23px,2.45vw,40px);margin:14px 0}h2{border-top:1px solid #95b2a9;padding-top:20px;margin-top:48px}label{display:block;position:sticky;top:0;background:#f6f7ef;padding:12px 0}input{vertical-align:middle;accent-color:#007367;width:28%}@media(max-width:780px){section{grid-template-columns:1fr}}@media print{label{display:none}h2{break-before:page}p{font-size:12pt}}</style><h1>Nova Kingston Sans · Reading proof</h1><label>Paragraph size <input type="range" min="12" max="38" value="20" oninput="document.body.style.setProperty('--size',this.value+'px');document.querySelector('output').value=this.value+' px'"> <output>20 px</output></label>'''+''.join(sections)+'</html>')
