#!/usr/bin/env python3
"""The repeated Blender commands of stages 03 and 04.

  python3 shared/stage.py render <slug> front|side|three-quarter|top
  python3 shared/stage.py check  <slug>
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import sprite

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents/skills/blender-lpm-skill/scripts"
QA = ROOT / ".agents/skills/blender-asset-qa/scripts/qa_check.py"
# camera of the sprite -> (rendered view to compare, lowest passing IoU; None is judged by eye)
VIEWS = {"front": ("front", 0.90), "side": ("side", 0.90), "three-quarter": ("quarter", 0.75), "top": ("top", None)}
PARTS = ('import bpy, json; print("##PARTS##" + json.dumps({o.name: [o["lpm_tris"], o["lpm_open_edges"], '
         'o["lpm_budget"]] for o in bpy.data.objects if "lpm_open_edges" in o}))')


def run(*cmd):
    done = subprocess.run([sys.executable, *map(str, cmd)], cwd=ROOT, text=True, capture_output=True)
    return done.returncode, done.stdout + done.stderr


def bl(*args):
    return run(SCRIPTS / "bl.py", *args)


def marked(output, marker):
    """The JSON printed after `marker`; stop with the log if the script never printed it."""
    for line in output.splitlines():
        if line.startswith(marker):
            return json.loads(line[len(marker):])
    raise SystemExit(f"{output[-3000:]}\nFAIL: Blender gave no result")


def qa_errors(report):
    # each face samples one palette point to get a flat colour, so its UV area is zero by design
    return [e for e in report["errors"] if "zero-area UV faces" not in e]


def render(slug, camera):
    view, minimum = VIEWS[camera]
    out = f"stages/03-model/output/{slug}-views"
    code, log = bl("--script", SCRIPTS / "render_views.py", "--", "--input",
                   f"stages/03-model/output/{slug}-model.blend", "--out", out, "--ortho")
    if code:
        raise SystemExit(log[-3000:])
    code, log = bl("--script", SCRIPTS / "compare_silhouette.py", "--", "--ref",
                   f"stages/02-views/output/{slug}-upscaled.png", "--render", f"{out}/{view}.png",
                   "--out", f"{out}/overlay.png")
    iou = marked(log, "##JSON##")["iou"]
    if minimum is None:
        print(f"IoU {iou}: judge {out}/overlay.png by eye")
        return
    print(f"{'PASS' if iou >= minimum else 'FAIL'}: IoU {iou}, needs {minimum}. Views in {out}/")
    if iou < minimum:
        raise SystemExit(1)


def check(slug):
    model = f"stages/03-model/output/{slug}-model.blend"
    final = ROOT / f"stages/04-texture/output/{slug}-final.blend"
    notes = final.with_name(f"{slug}-texture-notes.md")
    inspect = f"stages/04-texture/output/{slug}-inspect.json"
    for stale in (final, notes, ROOT / inspect):      # a failed check must not leave an older pass behind
        stale.unlink(missing_ok=True)

    code, log = bl("--blend", model, "--expr", PARTS)
    parts = marked(log, "##PARTS##")
    if not parts:
        raise SystemExit("FAIL: no parts made by finish_parts in this model")
    budget = next(iter(parts.values()))[2]
    failures = []

    code, log = bl("--blend", model, "--script", "stages/04-texture/references/check_colors.py", "--",
                   f"stages/01-intake/output/{slug}-palette.json")
    colours = next((l for l in log.splitlines() if l.startswith(("PASS:", "FAIL:"))), "FAIL: colour check crashed")
    if code or not colours.startswith("PASS:"):
        failures.append(colours)

    bl("--script", SCRIPTS / "inspect_scene.py", "--", "--input", model, "--out", inspect)
    code, gate = run(SCRIPTS / "gate_report.py", inspect, "--class", "static-prop", "--budget", budget)
    if code:
        failures.append("gate report:\n" + "\n".join(l for l in gate.splitlines() if "| FAIL |" in l))

    code, log = bl("--blend", model, "--script", QA, "--", "--objects", *parts)
    qa = marked(log, "@@JSON@@")
    failures += qa_errors(qa)

    if failures:
        raise SystemExit("FAIL\n" + "\n".join(failures))
    shutil.copy(ROOT / model, final)
    tris = sum(p[0] for p in parts.values())
    opened = sum(p[1] for p in parts.values())
    warnings = qa.get("warnings", [])
    size = gate.split("dims: ")[1].split(" · ")[0]
    notes.write_text("\n".join([
        f"# {slug} check notes", "", f"- Triangles: {tris} of {budget}", f"- Size (m): {size}",
        f"- Parts: {', '.join(parts)}", f"- Colours: {colours}", "- Gate report: PASS",
        "- Asset QA: PASS (zero-area UV faces are expected)",
        f"- Open edges: {opened}" + (" (closing them did not fit the budget; confirm)" if opened else ""),
        "- QA warnings:" if warnings else "- QA warnings: none", *[f"  - {w}" for w in warnings], ""]))
    print(notes.read_text())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render")
    r.add_argument("slug", type=sprite.check_slug)
    r.add_argument("camera", choices=VIEWS)
    c = sub.add_parser("check")
    c.add_argument("slug", type=sprite.check_slug)
    args = p.parse_args()
    render(args.slug, args.camera) if args.cmd == "render" else check(args.slug)
