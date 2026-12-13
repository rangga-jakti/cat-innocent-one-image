# The Mitts Were Supposed to Help

[![make.fun](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/rangga-jakti/cat-innocent-one-image/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/rangga-jakti/cat-innocent-one-image/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

One single-frame picture of a cat acting perfectly innocent, drawn by a
small pure Python program in a bold flat style.

The cat sits with its eyes closed and its front paws tucked into two
oversized white oven mitts, as if that settled the matter. It does not:
a tipped can of red paint, a trail of red pawprints leading straight to
the cat, a red smear on one mitt and paint on one ear tell the whole
story at thumbnail size, with no caption needed.

## Run

```sh
python3 main.py
```

Writes the picture to `/output/entry.png` (override the folder with
`MAKEFUN_OUTPUT_DIR`). The image is 1024 by 1024 pixels, well under the
1 MiB cap, and the program asserts that before it finishes. Shapes are
rasterised at double size and box downsampled for smooth edges, and the
PNG is encoded with the standard library only, so the entry runs
anywhere Python 3 does with nothing to install.
