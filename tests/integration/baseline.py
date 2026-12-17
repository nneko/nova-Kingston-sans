"""Materialize the historical comparison release only for tests and proofs."""
import hashlib
import os
from pathlib import Path
import tempfile
import zlib


def restore():
    src = Path('tests/fixtures/previous')
    dest = Path('build/validation/previous')
    dest.mkdir(parents=True, exist_ok=True)
    for style in ('Regular', 'SemiBold', 'Bold', 'Italic', 'Monospace'):
        stem = 'NovaKingstonSans-' + style
        expected = (src / (stem + '.sha256')).read_text().strip()
        path = dest / (stem + '.otf')
        digest = hashlib.sha256()
        with tempfile.NamedTemporaryFile(dir=dest, delete=False) as out:
            tmp = Path(out.name)
            try:
                for index, piece in enumerate(sorted(src.glob(stem + '.*.zlib'))):
                    if piece.name != f'{stem}.{index}.zlib':
                        raise ValueError(f'Unexpected chunk sequence for {stem}')
                    data = zlib.decompress(piece.read_bytes())
                    digest.update(data)
                    out.write(data)
                if digest.hexdigest() != expected:
                    raise ValueError(f'Historical comparison data damaged for {stem}')
            except BaseException:
                out.close()
                tmp.unlink()
                raise
        os.replace(tmp, path)
    return dest


if __name__ == '__main__':
    print(restore())
