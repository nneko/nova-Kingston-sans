"""Independent geometric controls for the native measurement stream."""
from array import array
from math import isclose
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from outline import compile_engine

# Clockwise square with a counter, quadratic arch and cubic arch.
square = [0,0,0, 1,0,100, 1,100,100, 1,100,0, 4]
hole = [0,25,25, 1,75,25, 1,75,75, 1,25,75, 4]
quad = [0,0,0, 2,50,100,100,0, 4]
cubic = [0,0,0, 3,0,100,100,100,100,0, 4]

with tempfile.TemporaryDirectory() as folder:
    exe = Path(folder) / "geometry"
    compile_engine(exe)

    def rows(units, values):
        result = subprocess.run([str(exe), str(units), "2000"],
                                input=array("d", values).tobytes(),
                                stdout=subprocess.PIPE, check=True)
        return result.stdout.decode("ascii").splitlines()

    audit = rows(2000, [0,*square,*hole,-1, 1,*quad,-1, 2,*cubic,-1, 3,-1])
    assert len(audit) == 4
    expected = [(2,1,75*100,100), (1,0,10000/3,50), (1,0,6000,75), (0,0,0,0)]
    for i, (line, (loops, holes, area, top)) in enumerate(zip(audit, expected)):
        data = list(map(float, line.split(",")))
        assert data[:6] == [i,loops,holes,0,0,top], data
        assert isclose(data[6], area, abs_tol=.0001), data
    widths = rows(1000, [65,*square,-1])
    assert list(map(float, widths[1].split(","))) == [65,50,50,2500,200,25,1,50,50,50,50]
print("Measurement controls passed")
