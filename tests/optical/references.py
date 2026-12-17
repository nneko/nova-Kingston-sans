from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from outline import prepare, compile_engine, measure
import hashlib,tempfile,subprocess,shutil,sys,json,csv
root=Path.cwd()
from assets import checked_inputs
assets=checked_inputs()
inputs=assets
with tempfile.TemporaryDirectory(dir='tests') as d:
 p=Path(d).resolve()
 (p/'aux').mkdir();(p/'tests').mkdir()
 (p/'validation/widths').mkdir(parents=True)
 shutil.copyfile('tests/manifest.csv',p/'tests/manifest.csv')
 shutil.copyfile('tests/optical/analyze.py',p/'aux/analyze.py')
 prepare(p/'aux')
 subprocess.run([sys.executable,'-B','aux/analyze.py']+[k+'='+str(assets[k]) for k in inputs],cwd=p,check=True)
 if len(sys.argv)>1:
  shutil.copytree(p/'validation/widths',Path(sys.argv[1]))
