"""Test individual joins, feet and counters independently of whole-glyph bounds."""
import math
import re
import unicodedata
from pathlib import Path
from xml.etree import ElementTree as ET
from fontTools.pens.recordingPen import RecordingPen
from fontTools.misc.bezierTools import cubicPointAtT
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont


def sub(a,b):
    return a[0]-b[0],a[1]-b[1]


def parallel(a,b,tol=.0001):
    return abs(a[0]*b[1]-a[1]*b[0]) < tol*math.hypot(*a)*math.hypot(*b)


def inspect(v,base,heavy,label):
    end=lambda i:v[i][1][-1]
    lines=[(i,end(i-1),end(i)) for i,(op,pts) in enumerate(v) if op=='lineTo' and math.dist(end(i-1),end(i))>1]
    flats=[a[1] for i,a,b in lines if abs(a[1]-b[1])<.02 and abs(a[0]-b[0])>12]
    if base in 'abdhKmMkNr':
        count={'h':2,'M':2,'m':3}.get(base,1)
        assert sum(abs(y)<.02 for y in flats)>=count,(label,flats)
    if base in 'pqrg':
        top=dict(p=1003.94,q=1003.99,r=1010,g=1016)[base]
        assert any(abs(y-top)<.1 for y in flats),(label,flats)
    if base in 'Ww':
        feet={round(p[-1][0]) for op,p in v if p and abs(p[-1][1])<.02}
        assert len(feet)>=2,(label,feet)
    if heavy and base in 'bd':
        joins=[(a,b) for _,a,b in lines if min(a[1],b[1])<80 and 95<max(a[1],b[1])<180]
        assert joins and all(abs(a[0]-b[0])<.01 for a,b in joins),(label,joins)
    if not heavy:return
    diag=[(i,sub(b,a)) for i,a,b in lines if abs(a[0]-b[0])>60 and abs(a[1]-b[1])>50]
    if base in 'MNWw':
        body=next(i for i,(op,_) in enumerate(v) if op=='closePath')
        edges=[d for i,d in diag if i<body and abs(d[1])>450]
        assert len(edges)==dict(M=4,N=2,W=8,w=8)[base],(label,edges)
        if base=='N':assert parallel(*edges),label
        if base=='M':
            midpoint=end(18)
            assert abs(midpoint[0]-end(6)[0])<.02,label
            for p,q in zip([end(17),*v[18][1]],reversed([end(18),*v[19][1]])):
                assert abs(p[0]+q[0]-2*midpoint[0])<.02 and abs(p[1]-q[1])<.02,label
            assert abs(v[18][1][1][1]-midpoint[1])<.02,label
    if base=='Q':
        assert len(diag)==6,(label,diag)
        sides=[d for i,d in diag if d[0]*d[1]<0]
        caps=[d for i,d in diag if d[0]*d[1]>0]
        assert len(sides)==4 and len(caps)==2 and parallel(*caps),label
        assert all(parallel(d,regular_axis) and parallel(d,(-caps[0][1],caps[0][0])) for d in sides),label
    if base=='1':
        assert len(diag)==2 and parallel(diag[0][1],diag[1][1]),label
        assert parallel(sub(v[1][1][0],end(0)),diag[-1][1]),label
    if base=='2':
        assert parallel(sub(end(12),v[12][1][1]),sub(v[13][1][0],end(12))),label
        for i in (4,9):
            assert parallel(sub(end(i),end(i-1)),sub(end(i-1),v[i-1][1][1])),label
        assert parallel(sub(end(9),end(8)),sub(v[10][1][0],end(9))),label
        assert parallel(sub(end(13),v[13][1][1]),sub(v[1][1][0],end(0))),label
    if base in '689':
        counters=[i for i,(op,_) in enumerate(v) if op=='moveTo'][1:]
        assert len(counters)==(2 if base=='8' else 1),label
        for i in counters:
            steps=4 if base=='8' else 8
            x=(end(i)[0]+end(i+steps//2)[0])/2
            y=(end(i)[1]+end(i+steps//2)[1])/2
            ry=abs(end(i)[1]-y)
            rx=abs(end(i+steps//4)[0]-x)
            assert min(rx,ry)>120,label
            if base!='8':assert abs(rx-ry)<.01,label
            for j in range(i+1,i+1+steps):
                curve=(end(j-1),*v[j][1])
                opposite=i+1+(j-i-1+steps//2)%steps
                for p,q in zip(curve,(end(opposite-1),*v[opposite][1])):
                    assert math.dist((p[0]+q[0],p[1]+q[1]),(2*x,2*y))<.02,label
                if base!='8':
                    for t in range(33):
                        assert abs(math.dist((x,y),cubicPointAtT(*curve,t/32))-rx)<.005,label


for style in ('Regular','SemiBold','Bold','Italic','Monospace'):
    root=Path('source')/style
    font=TTFont(Path('build/opentype')/f'NovaKingstonSans-{style}.otf')
    gs=font.getGlyphSet()
    rows={}
    seen=set()
    for sheet in ('Latin','Latin-Extended','Numerals','Halfwidth-and-Fullwidth-Forms'):
        for node in ET.parse(root/(sheet+'.svg')).iter():
            if not node.get('id','').startswith('glyph-'):continue
            cp=int(node.get('id')[6:],16)
            char=chr(cp)
            text=unicodedata.normalize('NFD',chr(cp-65248) if 0xff01<=cp<=0xff5e else char)
            base=text[0]
            if base not in 'UVabdhKmMkNrpqgWwQ12689' or not all(map(unicodedata.combining,text[1:])):continue
            seen.add(char)
            if char in 'UV':
                rows[char]=re.sub(r'translate\([^ ]+ ','translate(0 ',node.get('transform'))
            for kind in ('SVG','CFF'):
                pen=RecordingPen()
                if kind=='SVG':parse_path(node[0].get('d'),pen)
                else:gs[font.getBestCmap()[cp]].draw(pen)
                if style=='Regular' and char=='Q':
                    regular_axis=sub(pen.value[2][1][-1],pen.value[19][1][-1])
                inspect(pen.value,base,style in ('Bold','SemiBold'),(style,char,kind))
    assert rows['U']==rows['V'] and set('UVabdhKmMkNrpqgWwQ12689')<=seen
    print(style,len(seen),'terminal and join checks on SVG and CFF')
from fontTools.ttLib import TTFont
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.perimeterPen import PerimeterPen


def equivalent_width(glyph):
    area=AreaPen(gs)
    perimeter=PerimeterPen(gs)
    glyph.draw(area)
    glyph.draw(perimeter)
    return abs(2*area.value/perimeter.value)


def check_weight(two,six,nine,style,digits):
    ratio=two/((six+nine)/2)
    minimum=.98 if style in ('SemiBold','Bold') else .94
    assert minimum<=ratio<=1.04,(style,digits,ratio)


for style in ('Regular','SemiBold','Bold','Italic','Monospace'):
    font=TTFont(Path(f'build/opentype/NovaKingstonSans-{style}.otf'))
    gs=font.getGlyphSet()
    for digits in ('269','２６９'):
        two,six,nine=[equivalent_width(gs[font.getBestCmap()[ord(c)]]) for c in digits]
        check_weight(two,six,nine,style,digits)


def must_reject(check,case):
    try:
        check()
    except AssertionError:
        return
    raise AssertionError(f'Negative control escaped detection: {case}')


def shift(commands,i,dx=0,dy=0):
    op,points=commands[i]
    x,y=points[-1]
    commands[i]=(op,points[:-1]+((x+dx,y+dy),))


for style in ('Regular','SemiBold','Bold','Italic','Monospace'):
    font=TTFont(Path(f'build/opentype/NovaKingstonSans-{style}.otf'))
    gs=font.getGlyphSet()
    heavy=style in ('SemiBold','Bold')
    def sample(c):
        pen=RecordingPen()
        gs[font.getBestCmap()[ord(c)]].draw(pen)
        return pen.value

    for c in 'abdh':
        v=sample(c)
        i=next(i for i,(op,p) in enumerate(v) if op=='lineTo' and abs(p[-1][1])<.02)
        shift(v,i-1,dy=16)
        shift(v,i,dy=16)
        must_reject(lambda:inspect(v,c,heavy,style+c),style+c+' raised foot')
    for c in 'Ww':
        v=sample(c)
        x=v[0][1][0][0]
        for j,(_,pts) in enumerate(v):
            if pts and abs(pts[-1][0]-x)<.1 and abs(pts[-1][1])<.02:
                shift(v,j,dy=16)
        must_reject(lambda:inspect(v,c,heavy,style+c),style+c+' uneven feet')
    for digits in ('269','２６９'):
        a,b,c=[equivalent_width(gs[font.getBestCmap()[ord(ch)]]) for ch in digits]
        must_reject(lambda:check_weight(a*.90,b,c,style,digits),style+digits+' too thin')
    if heavy:
        for c,i in [('M',18),('N',6),('Q',4),('1',3),('2',4),('b',10),('d',5)]:
            v=sample(c)
            shift(v,i,dx=3)
            must_reject(lambda:inspect(v,c,True,style+c),style+c+' displaced join')
        for c in '689６８９':
            v=sample(c)
            for i,(op,_) in enumerate(v):
                if op=='moveTo' and i:
                    bad=v.copy()
                    shift(bad,i+1,dy=8)
                    base=unicodedata.normalize('NFKC',c)
                    must_reject(lambda:inspect(bad,base,True,style+c),style+c+' asymmetric counter')
    print(style,'negative controls rejected')
