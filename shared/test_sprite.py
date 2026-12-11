"""python3 shared/test_sprite.py"""
import tempfile
from pathlib import Path

from PIL import Image

import sprite


def refuses(slug):
    try:
        sprite.archive(slug)
    except SystemExit:
        return True
    return False


with tempfile.TemporaryDirectory() as tmp:
    sprite.STAGES, sprite.RUNS = Path(tmp, "stages"), Path(tmp, "runs")
    for d in ("01-intake/input", "01-intake/output", "03-model/output"):
        (sprite.STAGES / d).mkdir(parents=True)
        (sprite.STAGES / d / ".gitkeep").touch()
    assert refuses("box"), "empty stages"
    (sprite.STAGES / "01-intake/input/any-name.png").touch()
    (sprite.STAGES / "03-model/output/box-recipe.py").touch()
    assert refuses("other") and refuses("../x"), "wrong or unsafe slug"
    sprite.archive("box")
    assert (sprite.RUNS / "box/03-model/box-recipe.py").exists()
    assert (sprite.RUNS / "box/01-intake/input/any-name.png").exists()
    assert (sprite.STAGES / "03-model/output/.gitkeep").exists() and not sprite.leftovers()
    (sprite.STAGES / "03-model/output/box-recipe.py").touch()
    assert refuses("box"), "never overwrite a run"
with tempfile.TemporaryDirectory() as tmp:
    sprite.STAGES = Path(tmp, "stages")
    sprite.INTAKE = sprite.STAGES / "01-intake/output"
    (sprite.STAGES / "01-intake/input").mkdir(parents=True)
    sprite.INTAKE.mkdir()
    im = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
    im.paste((200, 50, 20, 255), (1, 0, 3, 4))

    def accepted(name, **options):
        path = Path(tmp, name)
        options.pop("image", im).save(path, **options)
        try:
            sprite.intake(path, "box")
        except SystemExit:
            return False
        assert Image.open(sprite.INTAKE / "box-source.png").getpixel((1, 0)) == (200, 50, 20, 255), name
        return True

    for name in ("a.png", "a.gif", "a.tga", "a.tiff"):
        assert accepted(name), name
    assert accepted("a.webp", lossless=True)
    assert not accepted("lossy.webp"), "lossy WebP"
    assert not accepted("a.bmp"), "BMP drops transparency"
    other = im.copy()
    other.putpixel((0, 0), (1, 2, 3, 255))
    assert not accepted("moving.gif", save_all=True, append_images=[other]), "animation"
print("ok")
