#!/usr/bin/env python3
"""Intake, upscale, views and archive for 8-bit sprite runs.

  python3 shared/sprite.py intake  <image> <slug>      (also upscales)
  python3 shared/sprite.py view    <slug> back|left|right|top <image or .txt grid> [--depth PIXELS]
  python3 shared/sprite.py status
  python3 shared/sprite.py upscale <slug> [--size 1024]
  python3 shared/sprite.py archive <slug>
"""
import argparse
import json
import re
import string
from pathlib import Path

from PIL import Image

STAGES = Path(__file__).resolve().parent.parent / "stages"
INTAKE = STAGES / "01-intake" / "output"
UPSCALE = STAGES / "02-views" / "output"
RUNS = STAGES.parent / "runs"
MAX_COLOURS = 256
SYMBOLS = string.digits + string.ascii_letters      # .txt grids: symbol = palette index, "." = empty
FORMATS = ("PNG", "GIF", "WEBP", "TGA", "TIFF")    # can keep transparency and exact colours


def art_scale(im):
    """Largest block size at which the image is a pure nearest-neighbour enlargement."""
    for n in range(min(im.size), 1, -1):
        if im.width % n == 0 and im.height % n == 0:
            small = im.resize((im.width // n, im.height // n), Image.NEAREST)
            if small.resize(im.size, Image.NEAREST).tobytes() == im.tobytes():
                return n
    return 1


def rgb(colour):
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def load_grid(path, palette):
    rows = path.read_text().split()
    if not rows or len({len(r) for r in rows}) != 1:
        raise SystemExit("Grid rows must all have the same length.")
    im = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, symbol in enumerate(row):
            if symbol != ".":
                index = SYMBOLS.find(symbol)
                if not 0 <= index < len(palette):
                    raise SystemExit(f"Unknown symbol {symbol!r} at row {y}, column {x}.")
                im.putpixel((x, y), (*rgb(palette[index]), 255))
    return im


def view(slug, face, image, depth=None):
    """Fit one extra view to the sprite's pixel grid and colours, whatever drew it."""
    data = json.loads((INTAKE / f"{slug}-palette.json").read_text())
    width, height = Image.open(UPSCALE / f"{slug}-view-front.png").size
    if face != "back" and not depth:
        raise SystemExit(f"The {face} view needs --depth (asset depth in sprite pixels).")
    size = {"back": (width, height), "top": (width, depth)}.get(face, (depth, height))
    path = Path(image)
    if path.suffix == ".txt":
        im = load_grid(path, data["palette"])
        if im.size != size:
            raise SystemExit(f"Grid is {im.width}x{im.height}, the {face} view is {size[0]}x{size[1]}.")
    else:
        im = Image.open(path).convert("RGBA")
    if path.suffix != ".txt" and im.size != size:      # an exact-size image is already on the grid: keep every pixel
        if im.getchannel("A").getextrema()[0] == 255:      # generators often return a flat background
            back = im.getpixel((0, 0))[:3]
            im.putdata([(0, 0, 0, 0) if max(abs(a - b) for a, b in zip(p, back)) <= 24 else p
                        for p in im.get_flattened_data()])
        box = im.getchannel("A").point(lambda a: 255 if a > 127 else 0).getbbox()
        if not box:
            raise SystemExit("Nothing but background in this image.")
        im = im.crop(box).resize(size, Image.NEAREST)
    colours = [rgb(c) for c in data["palette"]]
    im.putdata([(*min(colours, key=lambda c: sum((a - b) ** 2 for a, b in zip(c, p))), 255) if p[3] > 127
                else (0, 0, 0, 0) for p in im.get_flattened_data()])
    save_view(slug, face, im)


def save_view(slug, face, im):
    UPSCALE.mkdir(parents=True, exist_ok=True)
    im.save(UPSCALE / f"{slug}-view-{face}.png")
    zoom = max(1, 512 // max(im.size))
    im.resize((im.width * zoom, im.height * zoom), Image.NEAREST).save(UPSCALE / f"{slug}-view-{face}-preview.png")
    print(f"{face} view: {im.width}x{im.height}")


def check_slug(slug):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        raise SystemExit(f"Bad slug {slug!r}: use lowercase letters, digits and hyphens.")
    return slug


def leftovers():
    """Files from a run that are still in the stages."""
    folders = [STAGES / "01-intake" / "input", *sorted(STAGES.glob("*/output"))]
    return [f for d in folders for f in sorted(d.iterdir()) if f.name != ".gitkeep"]


def status():
    done = sorted(d.name for d in RUNS.iterdir() if d.is_dir()) if RUNS.is_dir() else []
    print("finished runs:", ", ".join(done) or "none")
    for output in sorted(STAGES.glob("*/output")):
        complete = any(f.name != ".gitkeep" for f in output.iterdir())
        print(f"{output.parent.name:12} {'COMPLETE' if complete else 'PENDING'}")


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
    scale = art_scale(im)
    data = {"width": im.width, "height": im.height, "art_scale": scale, "palette": palette}
    (INTAKE / f"{slug}-palette.json").write_text(json.dumps(data, indent=2))
    print(f"{im.width}x{im.height} (art scale {scale}), {len(palette)} colours: "
          + " ".join(f"{s}={c}" for s, c in zip(SYMBOLS, palette)))
    art = im.resize((im.width // scale, im.height // scale), Image.NEAREST)
    save_view(slug, "front", art.crop(art.getchannel("A").getbbox()))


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
    v = sub.add_parser("view")
    v.add_argument("slug", type=check_slug)
    v.add_argument("face", choices=("back", "left", "right", "top"))
    v.add_argument("image")
    v.add_argument("--depth", type=int)
    sub.add_parser("status")
    c = sub.add_parser("archive")
    c.add_argument("slug")
    args = p.parse_args()
    if args.cmd == "intake":
        intake(args.image, args.slug)
        upscale(args.slug, 1024)
    elif args.cmd == "view":
        view(args.slug, args.face, args.image, args.depth)
    elif args.cmd == "status":
        status()
    elif args.cmd == "upscale":
        upscale(check_slug(args.slug), args.size)
    else:
        archive(args.slug)
