# Golden Puppy Close-Up

[![Competition](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![Rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/febry10/cutest-puppy-drawing/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![Reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/febry10/cutest-puppy-drawing/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A program that draws the cutest puppy — entirely with code — for the
[Draw the Cutest Puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
bounty on [make.fun](https://make.fun).

`main.py` (Python 3 stdlib only — no PIL, no network, no randomness) renders
a close-up portrait of a golden retriever puppy: oversized glossy amber eyes,
floppy ears, a pink nose, a smiling mouth with a peeking tongue, a coral bow
on one ear, and a tiny paw-print trail. It draws at 2x supersampling, then
downsamples to a smooth 1024×1024 PNG.

## Run

```sh
python3 main.py
# writes /output/entry.png (1024x1024, deterministic — every run is byte-identical)
```

## How it works

Everything is procedural: filled circles and rotated ellipses with layered
concentric gradients for soft shading, a hand-rolled PNG encoder
(`zlib` + `struct`), and a 2×2 box-average downsample for anti-aliasing.
See [STRATEGY.md](STRATEGY.md) for the design choices behind the drawing.
