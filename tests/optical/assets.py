"""Reference sources paired with the checked-in resource digests."""
import hashlib
from pathlib import Path

inputs={'Chiron':'chiron/ChironGoRoundTC-Regular','ChironBold':'chiron/ChironGoRoundTC-Bold','ChironSemiBold':'chiron/ChironGoRoundTC-SemiBold','Noto':'noto/NotoSans-Regular','NotoBold':'noto/NotoSans-Bold','NotoItalic':'noto/NotoSans-Italic','Ubuntu':'ubuntu/Ubuntu-Regular','UbuntuBold':'ubuntu/Ubuntu-Bold','UbuntuItalic':'ubuntu/Ubuntu-Italic'}
inputs.update({'NotoCJK':'noto-cjk-tc/NotoSansCJKtc-Regular','NotoCJKBold':'noto-cjk-tc/NotoSansCJKtc-Bold','NotoMath':'noto-math/NotoSansMath-Regular','NotoSymbols':'noto-symbols-2/NotoSansSymbols2-Regular','UbuntuMono':'ubuntu-mono/UbuntuMono-Regular'})

def checked_inputs():
    hashes = {}
    for line in Path("resources/SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        path = Path(name)
        if path in hashes or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Invalid or duplicate resource digest for {path}")
        hashes[path] = digest
    result = {}
    for key, stem in inputs.items():
        suffix = ".otf" if key.startswith("NotoCJK") else ".ttf"
        path = Path("resources") / (stem + suffix)
        if path not in hashes:
            raise ValueError(f"No digest for {path}")
        result[key] = path.resolve()
    return result

def verify(directory):
    """Require identical headers, code points and all ten recorded metrics."""
    import json
    root = Path("tests/fixtures/widths")
    hashes = json.loads((root/"checksums.json").read_text())
    if set(hashes) != set(inputs):
        raise ValueError("Unexpected reference inventory")
    total = 0
    for key in inputs:
        name = key + ".csv"
        saved = (root/name).read_bytes()
        if hashlib.sha256(saved).hexdigest() != hashes[key]:
            raise ValueError(f"Fixture checksum mismatch for {name}")
        actual = (directory/name).read_bytes()
        if actual != saved:
            from itertools import zip_longest
            for line, (a, b) in enumerate(zip_longest(saved.splitlines(True), actual.splitlines(True)), 1):
                if a != b:
                    raise ValueError(f"{name} line {line} expected {a!r}, measured {b!r}")
        total += len(saved.splitlines()) - 1
    print(len(inputs), "verified reference files,", total, "measurements", flush=True)
