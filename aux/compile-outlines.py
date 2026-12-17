"""Build every Type 2 program from SVG geometry and text metadata."""
import argparse
import json, re
from fontTools.fontBuilder import FontBuilder
from fontTools.cffLib.specializer import generalizeCommands, programToCommands
import os
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

from fontTools.ttLib import TTFont
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.qu2cuPen import Qu2CuPen

STYLES = ('Regular', 'SemiBold', 'Bold', 'Italic', 'Monospace')


def paths(src, advances):
    index = {}
    for line in Path('aux', src.name + '.index').read_text().splitlines():
        key, ink, sheet = line.split(maxsplit=2)
        index[int(key, 16)] = (ink, sheet)
    if set(index) != set(advances):
        raise ValueError(f'{src}: coverage differs from the master')
    for sheet in sorted(src.glob('*.svg')):
        for group in ET.parse(sheet).iter():
            key = group.get('id', '')
            if not key.startswith('glyph-'):
                continue
            cp = int(key[6:], 16)
            if cp not in index:
                raise ValueError(f'{sheet}: duplicate or unknown {key}')
            ink, expected = index.pop(cp)
            if expected != sheet.name or int(group.get('data-advance')) != advances[cp]:
                raise ValueError(f'{sheet}: unexpected sheet or advance for {key}')
            if len(group) > 1 or (len(group) and (group[0].tag.split('}')[-1] != 'path'
                                                 or 'transform' in group[0].attrib)):
                raise ValueError(f'{sheet}: use one untransformed path for {key}')
            d = group[0].attrib['d'] if len(group) else ''
            if bool(d.strip()) != bool(int(ink)):
                raise ValueError(f'{sheet}: blank status changed for {key}')
            yield cp, d, bool(len(group) and group[0].get('data-optimize')=='1')
    if index:
        raise ValueError(f'{src}: missing {len(index)} glyphs')


def regroup(program, layout):
    """Reproduce legacy curve grouping without supplying any coordinate data."""
    commands = programToCommands(program[1:-1])
    result = [program[0]]
    pos = 0
    for entry in layout:
        op, count = entry.split(':')
        args = [None] * int(count)
        # Expand placeholder operand indices to determine the implied zeros.
        for kind, indices in generalizeCommands([(op, list(range(1, len(args)+1)))]):
            if pos >= len(commands):
                return program
            name, values = commands[pos]
            pos += 1
            if name != kind or len(values) != len(indices):
                return program
            for index, value in zip(indices, values):
                if index:
                    args[index-1] = value
                elif value:
                    return program
        if None in args:
            return program
        result.extend(args)
        result.append(op)
    return result + ['endchar'] if pos == len(commands) else program


POINT = r"-?\d+(?:\.\d+)? -?\d+(?:\.\d+)?"
SIMPLE = re.compile(f"(?:M{POINT}(?:L{POINT}|C{POINT} {POINT} {POINT})+Z)+")
SEGMENTS = re.compile(r"([MLCZ])([^MLCZ]*)")


def encode(d, width, optimize, layout):
    pen = T2CharStringPen(width, None, roundTolerance=0)
    if d and SIMPLE.fullmatch(d):
        # Keep explicit lines back to the start distinct from implicit SVG closure.
        for op, text in SEGMENTS.findall(d):
            v = [round(float(x)*65536)/65536 for x in text.split()]
            if op == 'M':
                pen.moveTo(tuple(v))
            elif op == 'L':
                pen.lineTo(tuple(v))
            elif op == 'C':
                pen.curveTo(tuple(v[:2]),tuple(v[2:4]),tuple(v[4:]))
            else:
                pen.closePath()
    elif d:
        recording = RecordingPen()
        parse_path(d, recording)
        if not recording.value or any(op == 'endPath' for op, pts in recording.value):
            raise ValueError('Empty or open SVG contour')
        rounded = RecordingPen()
        for op, pts in recording.value:
            points = tuple(tuple(round(x*65536)/65536 for x in point) for point in pts)
            if op == 'moveTo':
                start = points[0]
            if op == 'closePath':
                if rounded.value[-1][0] == 'moveTo':
                    raise ValueError('Empty contour')
                # parse_path adds a line back to the start for SVG Z.
                if rounded.value[-1] == ('lineTo', (start,)):
                    rounded.value.pop()
            rounded.value.append((op, points))
        rounded.replay(Qu2CuPen(pen, max_err=0.01, all_cubic=True))
    char = pen.getCharString(optimize=optimize and not layout)
    if layout:
        char.program = regroup(char.program, layout)
    char.compile()
    return char


def compile_style(style):
    src = Path('source', style)
    f = TTFont(recalcTimestamp=False, recalcBBoxes=False)
    f.importXML(str(src/'metadata.ttx'))
    info = json.loads((src/'dictionary.json').read_text())
    groups = src/'grouping.json'
    layout = json.loads(groups.read_text()) if groups.exists() else {}
    cm = f.getBestCmap()
    widths = {cp:f['hmtx'][name][0] for cp,name in cm.items()}
    missing = ET.parse(src/'extra/notdef.svg').getroot()[0]
    programs = {'.notdef':encode(missing.get('d'), f['hmtx']['.notdef'][0], missing.get('data-optimize')=='1', None)}
    for cp, d, optimize in paths(src, widths):
        name = cm[cp]
        programs[name] = encode(d, widths[cp], optimize, layout.get(name))
    ordered = {n:programs[n] for n in f.getGlyphOrder()}
    FontBuilder(font=f).setupCFF(info.pop('FontName'), info, ordered, {})
    result = f['CFF '].compile(f)
    out = Path('build/outlines', style + '.cff')
    out.parent.mkdir(exist_ok=True, parents=True)
    if not out.exists() or out.read_bytes() != result:
        with tempfile.NamedTemporaryFile(dir=out.parent, delete=False) as temp:
            temp.write(result)
        os.replace(temp.name, out)
    print(f'{style}: {len(cm)} checked, {len(ordered)} compiled', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('style', nargs='?', choices=STYLES)
    args = parser.parse_args()
    for style in ([args.style] if args.style else STYLES):
        compile_style(style)
