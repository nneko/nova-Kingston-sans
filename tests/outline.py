"""Stream unhinted HarfBuzz pen commands to the local C++ measurement process."""
from pathlib import Path
import os
import shlex
import subprocess
from array import array
import uharfbuzz as hb


def compile_engine(exe):
    compiler = shlex.split(os.environ.get("CXX") or "c++")
    subprocess.run([*compiler, "-O3", "-std=c++17", "-ffp-contract=off",
                    "tests/optical/optical-width.cpp", "-o", str(exe)], check=True)


def prepare(directory):
    import shutil
    shutil.copyfile(__file__, directory / "outline.py")
    compile_engine(directory / "optical-width")


class Commands(list):
    def moveTo(self, point):
        self.extend((0, *point))

    def lineTo(self, point):
        self.extend((1, *point))

    def qCurveTo(self, control, point):
        self.extend((2, *control, *point))

    def curveTo(self, first, second, point):
        self.extend((3, *first, *second, *point))

    def closePath(self):
        self.append(4)


def measure(exe, path, destination, ids=None):
    face = hb.Face(Path(path).read_bytes())
    font = hb.Font(face)
    font.scale = (face.upem, face.upem)
    if ids is None:
        assert face.glyph_count == 46492
        pairs = enumerate(range(face.glyph_count))
        units = 2000
    else:
        pairs = (tuple(map(int, line.split())) for line in ids.read_text().splitlines())
        units = 1000
    with destination.open("xb") as out, subprocess.Popen(
        [str(exe), str(units), str(face.upem)], stdin=subprocess.PIPE, stdout=out
    ) as process:
        for code, gid in pairs:
            if not 0 <= gid < face.glyph_count:
                raise ValueError((path, gid))
            commands = Commands([code])
            font.draw_glyph_with_pen(gid, commands)
            commands.append(-1)
            process.stdin.write(array("d", commands))
        process.stdin.close()
        if process.wait():
            raise subprocess.CalledProcessError(process.returncode, process.args)
