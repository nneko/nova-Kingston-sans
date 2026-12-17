"""Render the multilingual specimen and construction plates directly from release outlines."""
import math
import re
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.misc.bezierTools import curveLineIntersections


def face(path):
    return hb.Font(hb.Face(path.read_bytes()))


def glyph(font, c, x, y, z):
    pen = SVGPathPen(None, ntos=lambda n: str(round(n, 3)))
    gid = font.get_nominal_glyph(ord(c))
    if not gid:
        raise ValueError(c)
    font.draw_glyph_with_pen(gid, pen)
    return f'<path transform="translate({x:g} {y:g}) scale({z:g} {-z:g})" d="{pen.getCommands()}"/>'


def plate(title, h=340):
    return f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{title}" viewBox="0 0 1000 {h}"><title>{title}</title>'


def line(x, y, a, b, dash="none"):
    return f'<path d="M{x:g} {y:g}L{a:g} {b:g}" stroke="#cc552d" stroke-width="1.5" fill="none" stroke-dasharray="{dash}"/>'


def label(x, y, text):
    return f'<text x="{x}" y="{y}">{text}</text>'


def angle(font, char):
    pen = RecordingPen()
    font.draw_glyph_with_pen(font.get_nominal_glyph(ord(char)), pen)
    def center(y):
        hits = []
        for op, pts in pen.value:
            if op == 'moveTo':
                prev = start = pts[0]
                continue
            if op == 'closePath':
                pts = (start,)
            if op == 'curveTo':
                hits.extend(h.pt[0] for h in curveLineIntersections(
                    (prev, *pts), [(-4000, y), (4000, y)]))
            elif min(prev[1],pts[0][1]) <= y < max(prev[1],pts[0][1]):
                hits.append(prev[0]+(y-prev[1])*(pts[0][0]-prev[0])/(pts[0][1]-prev[1]))
            prev = pts[-1]
        if len(hits) != 2:
            raise ValueError((char, y, hits))
        return sum(hits)/2
    return math.degrees(math.atan2(center(1200)-center(200), 1000))


def refresh(page, regular):
    font = face(regular)
    start = page.index('<svg', page.index('<header>'))
    end = page.index('</svg>', start)
    from banner import banner
    page = page[:start]+banner(regular, True)+page[end+6:]
    a = plate('The same bowl with an ascender, a descender and an accented neighbour')
    for x,c in zip((45,302,560),'bpá'):
        a += glyph(font,c,x,242,.144)
    for y,x,w,t in [(1397,34,207,'Ascender'), (1020,28,770,'Body · 1,020'), (0,28,770,'Baseline · 0'), (-390,283,494,'Descender')]:
        v=242-.144*y
        a += line(x,v,w,v)+label(w+14,round(v+5),t)
    a += '</svg>'
    b = plate('The counter of a and the flat bar and curved bowl of 5')
    b += glyph(font,'a',40,281,.215)+glyph(font,'5',530,281,.167)
    b += line(150,211,296,211)+label(308,216,'Counter')
    b += line(241,148,296,107)+label(308,112,'Stem')
    b += line(658,55,803,55)+label(813,60,'Top bar')
    b += line(695,219,804,246)+label(814,251,'Lower bowl')
    b += line(38,281,952,281,'4 5')+'</svg>'
    c = plate('Forward slash, backslash and the diagonal joins of K')
    for char,x in zip('/\\K',(76,345,653)):
        c += glyph(font,char,x,260,.145)
    for x,char in [(76,'/'),(345,'\\')]:
        mid=x+.145*font.get_glyph_h_advance(font.get_nominal_glyph(ord(char)))/2
        dx=100*math.tan(math.radians(angle(font,char)))
        c += line(mid,58,mid,258,'4 5')+line(mid-dx,258,mid+dx,58)
    c += line(694,145,694,75,'4 4')+line(694,145,765,75)
    c += label(60,314,'Forward slash')+label(351,314,'Backslash')+label(645,314,'Direct stem join')+'</svg>'
    rows=''
    for style in ['Regular','SemiBold','Bold','Italic','Monospace']:
        other=face(regular.with_name('NovaKingstonSans-'+style+'.otf'))
        rows+=f'<tr><td>{style}</td><td>{angle(other,"/"):+.1f}°</td><td>{angle(other,chr(92)):+.1f}°</td></tr>'
    details=f"""<section id="construction"><small>04A / LETTER CONSTRUCTION</small>
<h2>One body, two directions</h2>
<p>Follow the bowls of <b>b</b> and <b>p</b>. Each touches the baseline and the 1,020-unit body line. In Regular the stem of b rises to about 1,397, just below the capital height. The stem of p drops to −390. In <b>á</b> the acute sits above the same body line without pushing the letter down.</p>
{a}
<h3>Where straight strokes meet curves</h3>
<p>The double-storey <b>a</b> has a small opening under its upper arch. Its lower bowl closes against the right stem, leaving a counter with a rounded left side. Preserve both spaces as the weight increases. On <b>5</b>, the top bar is level, the short stroke below it leans slightly and the lower bowl returns to the baseline. The Regular figure reaches 1,429 units, just below the capitals.</p>
{b}
<h3>Slashes and diagonal joins</h3>
<p>Keep the slash strokes steady through the middle and round their tips. In upright styles the pair leans in opposite directions. Italic shifts both strokes to the right. In <b>K</b> and <b>k</b>, join the diagonals directly to the stem. An extra bend at the join makes a small notch, especially in Bold.</p>
{c}
<table><thead><tr><th>Style</th><th>Forward slash</th><th>Backslash</th></tr></thead><tbody>{rows}</tbody></table>
<p>These angles describe the current outlines. Measure from vertical through the stroke centres at y = 200 and y = 1,200. Positive angles lean right as the stroke rises. Each diagonal follows its own construction.</p></section>"""
    marker='<section id="construction">'
    return page[:page.index(marker)]+details+page[page.index('<section><small>05 / RELEASE'):]


def specimen_row(font, header):
    """Draw the same outlined script samples in both banners."""
    groups = [(110,'Hbpá','Latin','letters'), (287,'7:45','Numerals','and punctuation'),
              (419,'Ω','Greek','omega'), (534,'Ж','Cyrillic','zhe'),
              (660,'あ','Japanese','a'), (786,'永','Han','eternity'),
              (909,'한','Korean','han')]
    description = 'Nova Kingston Sans. Latin H, b, p and á. Numerals and punctuation, 7:45. Greek omega. Cyrillic zhe. Japanese a. Han eternity. Korean han.'
    header = re.sub(r'<svg [^>]+>', '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="'+description+'" viewBox="0 0 1000 295">',header,count=1)
    header += '<path d="M35 135H965" stroke="#abc6bc" stroke-width="1"/>'
    for center, letters, script, meaning in groups:
        for text, baseline, scale, gap, colour in (
                (letters,205,.032,1 if script=='Numerals' else 5,'#123841'), (script,251,.010,0,'#00665f'),
                (meaning,274,.009,0,'#365957')):
            widths = [font.get_glyph_h_advance(font.get_nominal_glyph(ord(ch)))*scale for ch in text]
            x = center - (sum(widths)+gap*(len(text)-1))/2
            header += '<g fill="'+colour+'">'
            for ch,width in zip(text,widths):
                header += glyph(font,ch,x,baseline,scale)
                x += width+gap
            header += '</g>'
    return header
