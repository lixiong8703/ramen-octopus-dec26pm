# Eight Arms, One Ramen Pot

![make.fun](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0.svg)
![rank](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0/lixiong8703/ramen-octopus-dec26pm/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0/lixiong8703/ramen-octopus-dec26pm/reward.svg)

Entry for the make.fun competition
[Eight Arms, One Ramen Pot](https://make.fun/c/u-bryanphan-eight-arms-one-ramen-pot-918097a0).

A focused octopus chef in a hachimaki headband runs a busy ramen counter,
all eight arms working at once: lifting a strainer of noodles, ladling
broth, serving two bowls, sprinkling scallions, lifting a pot lid,
holding an egg with chopsticks, and shaking seasoning — over a row of
steaming ramen bowls under warm lantern light.

## Run

```sh
python3 main.py
```

Pure Python standard library, fully deterministic. Writes a 1024×1024
`entry.png` to `/output/entry.png` (falls back to `./entry.png` locally).
Drawing code is split by responsibility: `canvas.py` (raster primitives +
PNG writer) and `scene.py` (the illustration), with `main.py` as the
entry point. A preview of the current entry is committed as `entry.png`.

## License

MIT — see [LICENSE](LICENSE).
