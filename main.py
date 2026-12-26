"""Eight Arms, One Ramen Pot — entry point.

Draws the octopus ramen chef illustration (scene.py on canvas.py, pure
standard library, fully deterministic) and writes /output/entry.png
(1024x1024). Falls back to ./entry.png when /output is not writable,
so the same program previews locally.
"""
import os

from scene import draw


def main():
    png = draw().to_png_bytes()
    # gate self-check: PNG signature + 1 MiB cap from the competition rules
    assert png[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert len(png) <= 1024 * 1024, f"entry.png over 1 MiB: {len(png)}"
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        with open(out, "wb") as fh:
            fh.write(png)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
        with open(out, "wb") as fh:
            fh.write(png)
    print(f"wrote {out} ({len(png)} bytes)")


if __name__ == "__main__":
    main()
