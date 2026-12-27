# The Wisp Open — Official Golf Card

[![make.fun](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/vedreal/wisp-golf-dec27-01/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/vedreal/wisp-golf-dec27-01/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)

Every byte is a stroke.

Official round: player Bre-f-alamsyah, 10/10 holes, 3,121 total bytes
(holes 1-10: 116, 187, 151, 198, 316, 403, 432, 204, 645, 469),
rank 131/302.

A glowing wisp arcs over a night fairway toward the flag, its flight path
dotted with code glyphs. Under it sits a real golf scorecard from a real
Wisp Open round: the player's name, holes completed, and the program bytes
for every hole, counted as strokes. Fewer bytes, fewer strokes, same game.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024). Standard library only; Pillow is
used when available, and without it the committed `entry.png` is copied to
the output path unchanged.
