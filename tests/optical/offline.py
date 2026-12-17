"""Run the shared optical validation with the selected reference source."""
import runpy
import sys
from pathlib import Path

sys.argv.append('--csv')
runpy.run_path(str(Path(__file__).with_name("retest.py")), run_name="__main__")
