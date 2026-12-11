#!/usr/bin/env python3
"""Intake, upscale and archive for 8-bit sprite runs.

  python3 shared/sprite.py intake  <image> <slug>
  python3 shared/sprite.py upscale <slug> [--size 1024]
  python3 shared/sprite.py archive <slug>
"""
import argparse
import json
import re
from pathlib import Path

from PIL import Image

STAGES = Path(__file__).resolve().parent.parent / "stages"
INTAKE = STAGES / "01-intake" / "output"
UPSCALE = STAGES / "02-upscale" / "output"
RUNS = STAGES.parent / "runs"
MAX_COLOURS = 256
FORMATS = ("PNG", "GIF", "WEBP", "TGA", "TIFF")    # can keep transparency and exact colours


def check_slug(slug):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        raise SystemExit(f"Bad slug {slug!r}: use lowercase letters, digits and hyphens.")
    return slug


def leftovers():
    """Files from a run that are still in the stages."""
    folders = [STAGES / "01-intake" / "input", *sorted(STAGES.glob("*/output"))]
    return [f for d in folders for f in sorted(d.iterdir()) if f.name != ".gitkeep"]


def archive(slug):
    target = RUNS / check_slug(slug)
    if target.exists():
        raise SystemExit(f"{target} already exists. Nothing moved.")
    files = leftovers()
    outputs = [f for f in files if f.parent.name == "output"]
    foreign = [f.name for f in outputs if not f.name.startswith(f"{slug}-") and f.stem != slug]
    if not outputs or foreign:
        raise SystemExit(f"No run named {slug!r} in the stages. Nothing moved. Other files: {foreign}")
    for f in files:
        # runs/<slug>/<stage>/ keeps recipes at the same depth as in stages/, so their paths still resolve
        stage = f.parent.parent.name
        dest = target / stage / ("input" if f.parent.name == "input" else "") / f.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        f.rename(dest)
    print(f"moved {len(files)} items to runs/{slug}/")


def intake(image, slug):
    check_slug(slug)
    other = [f.name for f in leftovers()
             if f.parent.name == "output" and not f.name.startswith(f"{slug}-") and f.stem != slug]
    if other:
        raise SystemExit(f"Stages still hold another run: {other}. Archive it first (stage 06).")
    im = Image.open(image)
    if im.format not in FORMATS:
        raise SystemExit(f"{im.format} is not supported. Use {', '.join(FORMATS)}.")
    if getattr(im, "n_frames", 1) > 1:
        raise SystemExit("The image has several frames or pages. Save the one you want as its own file.")
    if im.format == "WEBP" and b"VP8 " in Path(image).read_bytes():
        raise SystemExit("Lossy WebP changes colours. Save it as lossless WebP or PNG.")
    im = im.convert("RGBA")
    if im.getchannel("A").getextrema()[0] == 255:
        raise SystemExit("No transparent background. Remove the background first (alpha 0), then rerun.")
    # Alpha is made fully on or off so the silhouette is unambiguous.
    im.putalpha(im.getchannel("A").point(lambda a: 255 if a > 127 else 0))
    counts = {}
    for n, (r, g, b, a) in im.getcolors(im.width * im.height):
        if a:
            key = f"#{r:02x}{g:02x}{b:02x}"
            counts[key] = counts.get(key, 0) + n
    if not counts or len(counts) > MAX_COLOURS:
        raise SystemExit(f"{len(counts)} colours found, expected 1 to {MAX_COLOURS}. Is this really 8-bit art (not lossy compressed)?")
    INTAKE.mkdir(parents=True, exist_ok=True)
    im.save(INTAKE / f"{slug}-source.png")
    palette = sorted(counts, key=counts.get, reverse=True)
    data = {"width": im.width, "height": im.height, "palette": palette}
    (INTAKE / f"{slug}-palette.json").write_text(json.dumps(data, indent=2))
    print(f"{im.width}x{im.height}, {len(palette)} colours: {' '.join(palette)}")


def upscale(slug, size):
    im = Image.open(INTAKE / f"{slug}-source.png")
    factor = max(1, size // max(im.size))
    UPSCALE.mkdir(parents=True, exist_ok=True)
    # Whole-number nearest-neighbour is the only resize that adds no new colours.
    im.resize((im.width * factor, im.height * factor), Image.NEAREST).save(UPSCALE / f"{slug}-upscaled.png")
    (UPSCALE / f"{slug}-upscale-notes.md").write_text(
        f"# Upscale notes\n\nMethod: nearest-neighbour\nScale factor: {factor}\n")
    print(f"scale {factor}x")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("intake")
    a.add_argument("image")
    a.add_argument("slug")
    b = sub.add_parser("upscale")
    b.add_argument("slug")
    b.add_argument("--size", type=int, default=1024)
    c = sub.add_parser("archive")
    c.add_argument("slug")
    args = p.parse_args()
    if args.cmd == "intake":
        intake(args.image, args.slug)
    elif args.cmd == "upscale":
        upscale(check_slug(args.slug), args.size)
    else:
        archive(args.slug)
