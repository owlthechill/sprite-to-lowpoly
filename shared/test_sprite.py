"""python3 shared/test_sprite.py"""
import tempfile
from pathlib import Path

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
print("ok")
