# Stage 06: Archive

Move the finished run out of the stages so the next one starts clean.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|--------------|---------------|-----|
| Stages 01 to 05 | `stages/*/output/`, `stages/01-intake/input/` | All files | The run |

## Process

1. Ask the user to confirm the run is finished.
2. Run `python3 shared/sprite.py archive <slug>`. It never overwrites an existing run.

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Archived run | `runs/[slug]/<stage>/` | Every file of the run |
