"""Check actual CFF programs, transformed fullwidth geometry and SVG edits."""
import hashlib, json
from pathlib import Path
from string import ascii_letters
from xml.etree import ElementTree as ET

from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont, newTable


def canonical(commands):
    # SVG Z can insert a redundant final line where CFF closes implicitly.
    result = []
    for op, pts in commands:
        if op == 'moveTo':
            start = pts[0]
        if op == 'closePath':
            while result[-1][0] == 'lineTo' and max(abs(x-y) for x,y in zip(result[-1][1][0], start)) < .001:
                result.pop()
        result.append((op, pts))
    return result


def compare(a, b, dx, label):
    a, b = canonical(a), canonical(b)
    assert len(a) == len(b), label
    for (op, u), (other, v) in zip(a, b):
        assert op == other and len(u) == len(v), label
        for (x, y), (xx, yy) in zip(u, v):
            assert max(abs(xx-x-dx), abs(yy-y)) < .01, label


for style, edits in json.loads(Path('tests/fixtures/svg-edits.json').read_text()).items():
    src = Path('source')/style
    f = TTFont(Path('build/opentype')/f'NovaKingstonSans-{style}.otf')
    cm = f.getBestCmap()
    old = {}
    for row in Path('tests/fixtures', style+'.sha256').read_text().splitlines():
        digest, name = row.split()
        old[name] = digest
    assert set(old) == set(f.getGlyphOrder())
    new = f['CFF '].cff[0].CharStrings
    assert f.reader['CFF '] == Path('build/outlines',style+'.cff').read_bytes()
    changed = {n for n in f.getGlyphOrder() if old[n] != hashlib.sha256(new[n].bytecode).hexdigest()}
    assert changed == {cm[ord(c)] for c in edits}, style
    gs = f.getGlyphSet()

    def draw(c):
        p = RecordingPen()
        gs[cm[ord(c)]].draw(p)
        return p.value

    checked = set()
    for file in sorted(src.glob('*.svg')):
        for g in ET.parse(file).iter():
            if not g.get('id','').startswith('glyph-'):
                continue
            c = chr(int(g.get('id')[6:],16))
            if c in edits:
                p = RecordingPen()
                parse_path(g[0].attrib['d'], p)
                compare(p.value, draw(c), 0, (style,c))
                checked.add(c)
    assert checked == set(edits)
    for c in ascii_letters:
        full = chr(ord(c)+65248)
        offset = (gs[cm[ord(full)]].width-gs[cm[ord(c)]].width)/2
        compare(draw(c), draw(full), offset, (style,c,full))
    print(style, len(edits), 'edits verified, all 52 fullwidth pairs matched')
