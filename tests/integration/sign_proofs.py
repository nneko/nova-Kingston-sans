"""Vector proofs from compiled glyphs. The alternative dollar is proof-only."""
import math
import pathops
import uharfbuzz as hb
from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from xml.etree import ElementTree as ET

def generate(out,styles,now,old,noto,symbol):
 def sheet(name,title,sub,columns,rows):
  w=1220; h=140+len(rows)*175
  parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="#133640" font-family="system-ui,sans-serif"><title>{title}</title><rect width="100%" height="100%" fill="#fcfbf6"/><text x="28" y="45" font-weight="700" font-size="30">{title}</text><text x="28" y="76" font-size="17" fill="#006d62">{sub}</text>']
  step=1000/len(columns)
  for j,col in enumerate(columns):
   parts.append(f'<text x="{198+(j+.5)*step}" y="114" text-anchor="middle" font-size="17">{col}</text>')
  for i,(label,cells) in enumerate(rows):
   y=127+i*175
   parts.append(f'<rect x="18" y="{y}" width="1184" height="173" fill="{("#ecf3eb" if i%2==0 else "#f7f8f2")}"/><text x="35" y="{y+92}" font-size="18">{label}</text>')
   for j,fn in enumerate(cells):parts.append(fn(198+(j+.5)*step,y+125))
  svg=''.join(parts)+'</svg>'
  ET.fromstring(svg)
  (out/name).write_text(svg)
 def glyph(f,c):
  return lambda x,y:symbol(f,ord(c),x,y,112,True)
 def greek(f,base):
  def shape(text):
   b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(f,b)
   return [(g.codepoint,p.x_offset,p.y_offset,p.x_advance) for g,p in zip(b.glyph_infos,b.glyph_positions)]
  seq=shape(base+'\u0344')
  assert seq==shape(base+'\u0308\u0301')==shape('ΐ' if base=='ι' else 'ΰ')
  assert all(g for g,*_ in seq)
  def draw(x,y):
   scale=104/f.face.upem
   cursor=-sum(g[-1] for g in seq)/2
   paths=[]
   for gid,dx,dy,advance in seq:
    pen=SVGPathPen(None,ntos=lambda n:str(round(n,2)));f.draw_glyph_with_pen(gid,pen)
    paths.append(f'<path transform="translate({x+(cursor+dx)*scale} {y-dy*scale}) scale({scale} {-scale})" d="{pen.getCommands()}"/>')
    cursor+=advance
   return ''.join(paths)
  return draw
 sheet('signs.svg','Nova Kingston Sans   /   Signs and numerals','The approved dollar is retained. Compare the lowercase curves and both numerals at the same type size.', ['Previous #','Revised #','Digit 4','Digit 7','Dollar','Lowercase s','Lowercase n'],[(s,[glyph(old[i],'#'),glyph(f,'#'),glyph(f,'4'),glyph(f,'7'),glyph(f,'$'),glyph(f,'s'),glyph(f,'n')]) for i,(s,f) in enumerate(zip(styles,now))])
 sheet('greek.svg','Greek   /   Dialytika and tonos','Standalone mark and actual HarfBuzz placement. All three equivalent spellings were checked for each vowel.', ['U+0344','Iota with both marks','Upsilon with both marks'],[(s,[glyph(f,'\u0344'),greek(f,'ι'),greek(f,'υ')]) for s,f in list(zip(styles,now))+([('Noto Sans',noto)] if noto else [])])
 sheet('greek-placement.svg','Greek   /   Accent placement','The previous fixture and the revised fonts use the same mark outline. The dots align with each vowel.', ['Previous iota','Revised iota','Previous upsilon','Revised upsilon'],[(s,[greek(old[i],'ι'),greek(f,'ι'),greek(old[i],'υ'),greek(f,'υ')]) for i,(s,f) in enumerate(zip(styles,now))])
