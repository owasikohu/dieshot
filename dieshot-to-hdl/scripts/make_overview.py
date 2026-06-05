#!/usr/bin/env python3
"""Phase-1 helper: gigapixel die image -> downscaled overview + grid scout tiles.
Usage: python make_overview.py <image> <outdir> [--ovwidth 2000] [--grid 3]
Requires: pyvips[binary].
"""
import argparse, os, pyvips

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image"); ap.add_argument("outdir")
    ap.add_argument("--ovwidth", type=int, default=2000)
    ap.add_argument("--grid", type=int, default=3, help="NxN scout tiles")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    im = pyvips.Image.new_from_file(a.image, access="random")
    W, H = im.width, im.height
    print(f"{a.image}: {W}x{H} ({W*H/1e6:.0f} Mpx)")
    pyvips.Image.thumbnail(a.image, a.ovwidth).write_to_file(f"{a.outdir}/overview.png")
    print(f"wrote {a.outdir}/overview.png ({a.ovwidth}px wide)")
    g = a.grid; tw, th = W // g, H // g
    for gy in range(g):
        for gx in range(g):
            x, y = gx * tw, gy * th
            out = f"{a.outdir}/scout_{gx}_{gy}.png"
            im.crop(x, y, tw, th).thumbnail_image(1400).write_to_file(out)
    print(f"wrote {g}x{g} scout tiles scout_GX_GY.png (read them; classify block types)")

if __name__ == "__main__":
    main()
