"""Publish web fonts and the repository licence in both format directories."""
import os
from notices import notice as notice_path
from pathlib import Path
import shutil
import tempfile
from fontTools.ttLib import TTFont

base = Path('build')
web = base/'woff'
for folder, notice in [(base/'opentype','README.txt'), (web,'web.txt')]:
    folder.mkdir(exist_ok=True, parents=True)
    shutil.copyfile('LICENSE', folder/'LICENSE')
    shutil.copyfile(notice_path(notice), folder/'README.txt')
for style in ('Regular', 'SemiBold', 'Bold', 'Italic', 'Monospace'):
    src = base/'opentype'/('NovaKingstonSans-'+style+'.otf')
    dst = web/(src.stem+'.woff')
    if dst.exists() and dst.stat().st_mtime_ns > max(src.stat().st_mtime_ns, Path(__file__).stat().st_mtime_ns):
        continue
    with TTFont(src, lazy=True, recalcTimestamp=False, recalcBBoxes=False) as f:
        f.flavor = 'woff'
        with tempfile.NamedTemporaryFile(dir=web, delete=False) as out:
            f.save(out, reorderTables=False)
    os.replace(out.name, dst)
