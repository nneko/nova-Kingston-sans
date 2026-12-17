"""Include the distribution terms even when only the OTF target is built."""
from pathlib import Path
import shutil

def notice(name):
    original = Path("resources") / name
    return original if original.is_file() else Path(__file__).parent / "notices" / name


if __name__ == '__main__':
    dest = Path('build/opentype')
    shutil.copyfile('LICENSE', dest/'LICENSE')
    shutil.copyfile(notice('README.txt'), dest/'README.txt')
