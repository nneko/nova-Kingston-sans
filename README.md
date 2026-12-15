# Nova Kingston Sans 1.0

[Illustrated specification](docs/Specification.html) · [Spacing comparison](tests/results/spacing.svg) · [Reference sources](resources/Sources.csv)

## Choose a format

Install the OTF files in build/opentype for desktop use. The WOFF files in build/woff are for websites. Both sets use identical CFF glyph programs and OpenType layout tables. Each folder contains the five styles, a README and the SIL Open Font License. Font data is independent of processor architecture. Version 1.0 appears in name IDs 3 and 5 and in the CFF version. The binary head revision is the number 1.

## Reproduction

Use Python 3, fontTools 4.58.5, make and Pillow with FreeType. Run from this component directory. For a fresh build, copy the source, resources, aux and tests directories plus LICENSE and Makefile into a new directory without build outputs. Then run make and make test. The build uses exclusive font creation. Keep the release files intact when experimenting.

The 495 SVG sheets under source document individual glyphs. The approved.cff vector masters lock cubic geometry. The compiler combines each master with metadata.ttx and spacing.fea. Generate a new copy of the specification with the command below.

    python3 -B aux/specification.py tests/spec-review.html

The integration suite checks all 46,491 mappings per style, glyph program hashes, positioning, clearance, fontTools compilation, versions and decompressed web font tables. Run the FreeType scan locally with the command below. On native Linux with RAQM-enabled Pillow omit --local to exercise additional shaping checks. The supplied render log records the macOS run.

    python3 -B tests/integration/render.py --local

## Reference assets and licences

All reference fonts are unmodified. Preserve the notices and licences in each resource directory. The seven families contain 28 font files. Chiron GoRound TC and the added Noto families use SIL OFL 1.1. Ubuntu and Ubuntu Mono use the Ubuntu Font Licence. The supplied Noto Sans 1.04 includes its Apache 2.0 licence. The project licence applies to Nova Kingston Sans. Reference fonts retain their own licences.

Each downloaded asset has an adjacent .url.txt with the exact request URL and SHA-256. Sources.csv records the same information centrally. The URLs track upstream main branches. Use the bundled files and hashes to reproduce this snapshot. Hardware, Python, compilers and system graphics libraries are external prerequisites.

## Optical validation

On macOS with Apple command line tools and CoreText, run the following commands with a new results path. No reference font installation or network access is needed.

    python3 -B tests/optical/benchmark.py tests/new-comparison
    c++ -include cstring -std=c++17 tests/integration/layout.cpp -framework CoreText -framework CoreFoundation -framework CoreGraphics -o tests/layout
    python3 -B tests/integration/layout.py tests/layout

Compare the first command’s balance directory to tests/results/expanded/balance. Summary arrays report matched glyphs, median, p90, p95 and p99. There are 46,468 visible matches per face. U+2031, U+203D, U+20BF, U+2120, U+2303 and U+2304 lack optical peers and remain unscored. The 17 intentionally blank mappings are excluded.

The historical optical benchmark used a different Noto Sans file. Historical measurements remain in tests/fixtures/widths. Run python3 -B tests/optical/retest.py with zsh and fontTools available to /usr/bin/python3 to reproduce that comparison from fixtures. The expanded benchmark regenerates measurements from the bundled binaries. tests/results/benchmark.py.log records exact matches with historical inputs. The supplementary offline.py test covers the smaller original supplied subset.

## Approved lowercase forms

[Compare the five styles](tests/results/kingston.svg) or [read the paragraph proof](tests/results/reading.html). Regular n has a flat shoulder of approximately 420 units. The upright r branches from the full-height stem. The original two-storey a is preserved. Each style includes 12 updated n forms and nine r forms. The prior fonts under tests/fixtures/previous are for comparison only.

## Spacing

Lowercase to is tightened in the proportional styles, including t followed by o with ogonek in the same kerning class. The fixed-width font moves t 50 units to the right within its cell before o. No advance widths change. The before column of the Kingston SVG shows the approved outlines immediately before the pair adjustment. The paragraph proof compares the preceding release with the final design.

## Release verification

Run these commands from the project root with skia-pathops and the dependencies above. Contour comparisons require macOS and the Apple command line tools. Use the existing tests/fixtures/previous folder as the reference. The original area progression tolerance of 0.5% applies. The new adjacent-letter check compares overlaps at eight sizes. The optical comparisons use continuous scores.

    python3 -B tests/integration/release_shoulders.py tests/fixtures/previous
    python3 -B tests/integration/release_geometry.py tests/fixtures/previous
    python3 -B tests/integration/contours.py tests/fixtures/previous
    python3 -B tests/integration/adjacent.py tests/fixtures/previous
    python3 -B tests/integration/specimen.py
    python3 -B tests/integration/recompile.py

The packaged rendering results cover macOS arm64 with FreeType. Native Linux x86_64 and aarch64 remain unverified for this revision. Historical fixture data and historical revision.py refer to earlier design stages. Use release_shoulders.py for this release.
