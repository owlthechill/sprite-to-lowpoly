---
name: sprite-to-lowpoly
description: Run the sprite to low-poly model workflow, from a new sprite or from where the current run stopped.
disable-model-invocation: true
---

# Sprite to Low-Poly

All paths are relative to the project root.

1. Read `AGENTS.md` and find the starting stage:
   - A sprite path was given: copy it into `stages/01-intake/input/` and start at stage 01. If the stages hold another run, ask whether to archive it first.
   - Otherwise: start at the first PENDING stage. With empty stages and no image in `input/`, ask for the sprite.
2. For each stage up to 05, read its `CONTEXT.md` (routing in `CONTEXT.md`) and complete it. A stage is done when every file in its Outputs table exists and every Audit check passes.
3. At each Checkpoint, show what it lists and wait for the user's decision.
4. After stage 05, report the files and check results, then run stage 06 once the user confirms the run is finished.
