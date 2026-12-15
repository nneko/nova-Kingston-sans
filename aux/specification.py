from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from pathlib import Path
import sys,json
styles=['Regular','SemiBold','Bold','Italic','Monospace']
fonts={s:TTFont('build/opentype/NovaKingstonSans-'+s+'.otf') for s in styles}
def glyph(c,s='Regular'):
 f=fonts[s];return f.getGlyphSet()[f.getBestCmap()[ord(c)]]
def path(c,x,y,k,s='Regular'):
 p=SVGPathPen(None,ntos=lambda n:str(round(n,3)));glyph(c,s).draw(p)
 return f'<path transform="translate({x} {y}) scale({k} {-k})" d="{p.getCommands()}"/>'
def word(w,x,y,k,s='Regular'):
 a=''
 for c in w:
  a+=path(c,x,y,k,s);x+=glyph(c,s).width*k
 return a
def svg(a,h=360):
 return f'<svg role="img" viewBox="0 0 1000 {h}" xmlns="http://www.w3.org/2000/svg">{a}</svg>'
def line(x,y,u,v):
 return f'<path d="M{x} {y}L{u} {v}" stroke="#d35d32" fill="none" stroke-width="1.6"/>'
def dim(x,y,u,v):
 a,b=(0,6) if y==v else (6,0)
 return line(x,y,u,v)+line(x-a,y-b,x+a,y+b)+line(u-a,v-b,u+a,v+b)
def label(x,y,t):
 return f'<text x="{x}" y="{y}">{t}</text>'
def table(head,rows):
 return '<table><thead><tr>'+''.join('<th>'+x+'</th>' for x in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'
a=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nova Kingston Sans · Design specification</title><style>body{margin:0 auto;padding:5%;max-width:1000px;color:#142e37;font:17px/1.55 system-ui,sans-serif;background:#fffefa}header,section{padding:22px 0;border-top:2px solid #006b61}h1,h2,h3{line-height:1.2}h1{font-size:clamp(32px,5vw,62px);margin:18px 0}h2{font-size:30px}small,b,th{color:#006b61}svg{width:100%;background:#f0f5ef;fill:#123841;display:block;margin:18px 0}text{font:17px system-ui;fill:#00665f}table{width:100%;border-collapse:collapse;font-size:clamp(10px,1.4vw,16px)}td,th{border-bottom:1px solid #bed2ce;text-align:right;padding:7px 3px;font-variant-numeric:tabular-nums}td:first-child,th:first-child{text-align:left}a{color:#006b61}p{max-width:82ch}figure{margin:0;break-inside:avoid}h2,h3{break-after:avoid}@media print{body{font-size:11pt;padding:0}section{break-before:page}svg{max-height:34vh}table{font-size:10pt}}</style><header><small>N-OS. 0S.  /  TYPE DESIGN  ·  1.0</small><h1>Nova Kingston Sans</h1><b>Construction specification &amp; production controls</b>'''.replace('N-OS. 0S.','n-os. 0S.')]
a.append(svg(word('Nova Kingston Sans',35,100,.051)+word('H E O e  0123',36,242,.068),285))
a.append('''<p class="lead">Nova means new. Kingston gives the typeface its voice.</p><p>In Kingston, Jamaica’s capital and creative hub, a dance poster has to catch your eye across the street. A street sign has to make sense at a glance. Nova Kingston Sans takes its cue from both. Broad, steady capitals give a headline presence. Rounded strokes and generous spaces inside the letters bring warmth to a line of text.</p><p>Look at the word <strong>Kingston</strong>. The upright strokes of the two n’s set a rhythm. The g dips below the line, the s changes direction, and the round o opens a little space before the final beat. That mix of order and movement is how the family expresses the city’s energy.</p><h2>Three influences in the lettering</h2><p><b>Chiron GoRound TC</b> supplied the starting outlines. Its rounded stroke endings informed the soft caps of the H and the way the curves flow into straight strokes. That shared construction also connects the Latin and East Asian forms.</p><p><a href="https://www.marksimonson.com/fonts/view/proxima-nova/"><b>Proxima Nova</b></a> inspired the balance between simple geometry and comfortable reading proportions. Compare the nearly circular o with the narrower n and the open mouth of the e.</p><p><a href="https://www.typography.com/fonts/gotham"><b>Gotham</b></a> inspired the directness of the capitals. The wide stance of the H and the clear horizontal arms of the E give short labels the confidence of street lettering.</p><div class="sample"><small>READING SAMPLE</small><p>Kingston signs &amp; sounds</p>She sings as the sun sets. A string of lights swings across the street.</div><p><b>Authority.</b> Each style’s approved.cff fixes the cubic outlines, metadata.ttx sets metrics and mappings, and spacing.fea governs pair positions. The 99 SVG sheets per style are inspection proofs. All dimensions below are in font units unless stated otherwise. The measurements describe these masters. Apply them to analogous forms with optical judgement.</p></header><section><small>01 / PROPORTIONS</small><h2>Build on the baseline</h2><p>The em is 2,000 units. Baseline 0, nominal x-height 1,020 and cap height 1,460. Typographic ascender 2,320, descender −680, line gap 0. Keep these line metrics across weights. Rounded and extended forms have individual extrema.</p>''')
b=word('Hoxe',45,296,.16)
for v,t in [(1460,'Cap  1,460'),(1020,'x-height  1,020'),(0,'Baseline  0'),(-350,'−350  guide')]:b+=line(20,296-v*.16,817,296-v*.16)+label(830,302-v*.16,t)
a.append(svg(b,395))
rows=[]
for c in 'HEOoxnedgp':
 g=glyph(c);p=BoundsPen(None);g.draw(p);x,y,X,Y=p.bounds
 rows.append([c,g.width,*[round(z,1) for z in [x,X-x,g.width-X,y,Y]]])
a.append(table('Regular|Advance|Left|Ink width|Right|Bottom|Top',rows))
a.append('''<p>Align a base and its accented forms by the base contour. Exclude detached accents when testing the baseline. Preserve descenders and round overshoots. The lowercase e has a level inner shelf at y 590.9 and a horizontal underside at y 468.0. Reject local downward dips on this shelf.</p></section><section><small>02 / STROKE SYSTEM</small><h2>Measure the stem away from the join</h2>''')
b=path('H',58,330,.195)+dim(77,105,110,105)+line(110,105,158,80)+label(164,84,'170')+dim(188,170.7,188,200.7)+label(196,192,'153.9')+dim(77,350,307,350)+label(134,377,'1,178.6 ink')
b+=path('E',398,330,.195)+dim(537,45.4,537,77.7)+line(537,45,590,23)+label(596,29,'165.4')+path('e',705,330,.22)+dim(837,200,837,227)+label(846,220,'122.9')+label(707,374,'Counter shelf')
a.append(svg(b,400))
a.append('''<p>The original 11.90 vertical design target is optical guidance. Its original drawing scale is unverified. The Regular H stem measures 170 units, equal to 8.50% of the em or 11.64% of nominal cap height. Use the measured 170-unit stem for production comparisons. The H crossbar spans y 663.1–817.0. Keep the E middle arm shorter than the outer arms. Preserve the open right aperture on e.</p>''')
a.append(table('H master|Weight|Stem¹|Bar|Advance|Ink bottom|Ink top',[[s,fonts[s]['OS/2'].usWeightClass,w,h,glyph('H',s).width,y,Y] for s,w,h,y,Y in zip(styles,[170,216,242,170,190.4],[153.9,199.9,225.9,153.9,153.9],[0,-23,-36,0,0],[1459.5,1482.5,1495.5,1459.5,1459.5])]))
a.append('''<p>¹ Horizontal section through a straight stem. Preserve the heavier styles’ outward expansion. Inspect thick joins and dense characters optically. Thin horizontal strokes and reduced bar heights protect enclosed white space. No global tracking or outline scaling is applied to correct a single pair.</p></section><section><small>03 / CURVATURE</small><h2>Rounded ends and open counters</h2>''')
b='<path d="M80 305 V146 C80 104.05 114.05 70 156 70 H344 C385.95 70 420 104.05 420 146 V305Z"/>'
b+=line(80,146,80,104)+line(114,70,156,70)+line(344,70,386,70)+line(420,104,420,146)
for x,y in [(80,146),(80,104),(114,70),(156,70),(344,70),(386,70),(420,104),(420,146)]:b+=f'<circle cx="{x}" cy="{y}" r="4" fill="#d35d32"/>'
b+=dim(156,42,344,42)+label(204,30,'94 flat')+dim(451,70,451,146)+label(462,115,'38')+label(78,340,'H terminal · cubic control handles')
b+=path('o',592,304,.255)+dim(746,175,831,175)+label(754,164,'333')+dim(617,318,874,318)+label(680,344,'1,010 outer')
a.append(svg(b,370))
a.append('''<p><b>Regular H.</b> Two 38-unit corner arcs flank a 94-unit flat. The left corner starts at (97.7, 1421.5), follows controls (97.7, 1442.5) and (114.7, 1459.5), then reaches (135.7, 1459.5). Keep the tangents vertical at the side and horizontal on top. Reject dimples or reversed handles.</p><p><b>Corner practice.</b> The Regular E upper-left turn spans about 94 × 108.5. Its top arm tip spans 83.1 × 165.4 across the full end. These are cubic envelopes. A universal circular fillet would change the shape. Retain intentional square joins inside H and the level ledge inside e.</p><p><b>Regular o.</b> Center (602.5, 505), outer axial radius 505 and inner axial radius 333. Wall at the axes 172. Use four smooth quadrants on each loop with opposite winding. Confirm that the counter stays open after rasterization.</p></section><section><small>04 / SLANT &amp; RHYTHM</small><h2>Move ink without losing the grid</h2>''')
b=path('H',32,318,.19,'Italic')+line(38,318,38,38)+line(38,318,87,38)+'<path d="M38 113 A205 205 0 0 1 73.6 116" stroke="#d35d32" fill="none" stroke-width="3"/>'+label(101,26,'10° from vertical')
for i,c in enumerate('row'):
 x=366+201.6*i;b+=path(c,x,282,.126,'Monospace')+line(x,69,x,310)
b+=line(970.8,69,970.8,310)+dim(366,325,567.6,325)+label(387,352,'1,600 per cell')
a.append(svg(b,380))
a.append('''<h3>Lowercase n, r and a</h3><p>The horizontal top of the Regular n runs for 420 font units before turning down. The shoulder begins 55 units farther right than the original, scaled for Monospace. Keep both stems and the top height fixed. The r has an upright stem with a separate rising shoulder and a rounded tip. Italic follows the family slant. Retain the double-storey a throughout. Tighten lowercase to by 120 units in Regular and Italic, 106 in SemiBold and 101 in Bold. Monospace moves the t 50 units right before o inside its existing cell.</p><p>The lowercase s takes its spine and terminal angles from S. The strokes are heavier than a simple reduction of the capital. Match its side strokes to the n, leaving the inner curves and apertures open. Regular measures 170 units on each side, SemiBold 216, Bold 242 and Monospace 190.4. After removing the slant, Italic measures 170.</p><h3>Shared soft corners</h3><p>Use a 38-unit corner on comparable exposed Regular vertical stems, including b, d, p and q. Preserve the original step, advance and bowl. Separate angled terminals, structural joins, technical symbols and script-specific construction keep their own geometry. This leaves a short flat between the curves. Keep the original g step, bowl and descending hook. Keep the n shoulder and preserve its square interior join. Scale the outer corners with the stem width. SemiBold uses 48.3 units and Bold 54.1. Italic applies the Regular corner before slanting. Monospace uses 42.6 horizontal and 38 vertical units. Set cubic handles to 55.2% of the respective corner extent to keep the tangent continuous. <a href="../tests/results/paragraphs.html">Compare paragraphs across all five styles</a>.</p><p>The Latin italic leans 10° to the right. Use Δx = Δy × tan(10°) to check slope. The metadata angle is −10°. Dense East Asian forms use a reduced 6° treatment. Keep box-drawing forms upright. Monospace uses 1,600 units for every advancing glyph and zero for nonspacing entries. Retain character-specific width compensation.</p><p>Use the OpenType kern feature for pair adjustments. Keep default advances and tracking intact. In Monospace use x-placement only. Check a whole word because neighboring shifts interact. A renderer that disables kerning retains the original spacing.</p>''')
a.append(table('brown|br|ro|ow|wn|Change in advance',[[s,*r,sum(r)] for s,r in zip(styles,[[-14,-77,-49,-17],[-13,-72,-46,-16],[-12,-68,-43,-15],[-12,-66,-42,-15]])]+[['Mono · first glyph shift',90,30,-45,0,0]]))
a.append('''<p>Regular closes br by 14 units, ro by 77, ow by 49 and wn by 17. In Monospace the b, r and o shifts reduce the first two visible gaps by 60 and 75 units. The gap before w opens by 45. The word remains five cells wide. <a href="../tests/results/spacing.svg">View all five comparisons</a>.</p></section><section><small>05 / RELEASE CONTROLS</small><h2>Preserve the 1.0 masters</h2><p>Each style covers 46,491 code points, including 17 deliberate nonprinting entries. The .notdef program is additional. Compare each glyph program against the approved digest. Preserve contour counts, winding, counters, stroke terminals and mappings. Check visible punctuation separately from spaces. U+2007 matches zero, U+2008 matches the period, U+200B has zero advance.</p><p>Compare Han, kana and Hangul within their own script groups. Keep Chiron-derived stroke topology and component relationships. Use character-specific stroke compensation for crowded forms. A Unicode assignment identifies a character, while the approved master supplies its geometry. A changed contour or lost hole requires inspection.</p><p>Sample 32 horizontal and 32 vertical scanlines per glyph. Compare the lower quartiles of filled runs, ink density and twice area divided by perimeter. Center log ratios within each script and font, then take the median over families. Weight the four terms 27%, 23%, 32% and 18%. The risk score combines 55% absolute weighted mean with 45% weighted absolute deviations. Review the tails, especially groups with fewer than ten members. Missing references remain unscored.</p><p>Check 16, 32 and 64 px for expected ink. Check pair clearance at 16, 24, 32, 48, 64, 96, 160 and 400 px. Confirm zero overlaps at half coverage, correct advances and unchanged mono columns. Keep manual review focused on the selected 24 characters. See the project README for test commands.</p></section></html>''')
from fontTools import subset
from io import BytesIO
import base64
css=[]
for face,weight in [('Regular',400),('Bold',700)]:
 opt=subset.Options()
 opt.name_IDs=['*']
 opt.layout_features=['*']
 opt.recalc_timestamp=False
 font=TTFont('build/opentype/NovaKingstonSans-'+face+'.otf',recalcTimestamp=False)
 part=subset.Subsetter(options=opt)
 part.populate(unicodes=list(range(32,592))+list(range(8192,8304))+[0x2212,0x2192,0x394])
 part.subset(font)
 font.flavor='woff'
 buf=BytesIO();font.save(buf)
 css.append('@font-face{font-family:KingstonProof;font-weight:'+str(weight)+';font-display:swap;src:url(data:font/woff;base64,'+base64.b64encode(buf.getvalue()).decode()+') format("woff")}')
css.append("""body{font-family:KingstonProof,system-ui,sans-serif;font-size:18px;line-height:1.6}text{font-family:inherit;font-size:16px}#system:checked~main{font-family:system-ui,sans-serif}label{cursor:pointer;display:inline-block;margin:0 18px 16px 3px;font-size:16px}input{accent-color:#006b61}p{max-width:76ch}.lead,.sample p{font-size:clamp(22px,3.2vw,34px);line-height:1.35;color:#006b61;margin:18px 0}.sample{border-left:4px solid #d35d32;padding:12px 24px;margin:30px 0;background:#f0f5ef}small{letter-spacing:.05em}table{font-variant-numeric:tabular-nums}th,td{overflow-wrap:anywhere}h2{margin-top:36px}@media print{label,input{display:none}body{font-size:11pt}}""")
controls="""<body><input type="radio" name="face" id="kingston" checked><label for="kingston">Nova Kingston Sans</label><input type="radio" name="face" id="system"><label for="system">System font</label><main>"""
page=chr(10).join(a).replace('</style><header>',''.join(css)+'</style>'+controls+'<header>').replace('</html>','</main></body></html>')
with open(sys.argv[1] if len(sys.argv)>1 else 'source/Specification.html','x') as f:f.write(page)
