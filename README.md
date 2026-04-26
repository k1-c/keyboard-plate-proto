# keyboard-plate-proto

Moonlander-inspired single-side keyboard switch plate, generated parametrically with [CadQuery](https://github.com/CadQuery/cadquery).

This is the **first prototype** — one half of a future split keyboard:

- 5 columns × 3 rows main matrix
- 3-key thumb cluster (gentle inward arc)
- 18 keys total
- Cherry MX–compatible square cutouts (14.0 mm + tolerance)
- column-staggered layout
- 3 mm flat plate, FDM-friendly
- 4 × M3 mounting holes near the corners

The goal is a **testable prototype** to verify key spacing, switch fit, hand position, and thumb cluster placement before moving on to a PCB layout and a full split pair.

> Not a Moonlander clone — a Moonlander-*inspired* prototype. Parametric design is prioritized over visual polish.

---

## Project layout

```
keyboard_plate.py      # main parametric model (18 keys)
calibration.py         # tiny coupon to dial in switch fit tolerance
exports/
  keyboard_plate.stl   # mesh — slice this
  keyboard_plate.step  # CAD interchange (FreeCAD / Fusion / OnShape)
  calibration.stl
  calibration.step
mise.toml              # pinned Python via mise
requirements.txt       # CadQuery
.gitignore
README.md
```

---

## Setup

Python is managed with [mise](https://mise.jdx.dev/).

```bash
mise install                                  # installs Python 3.12.x and creates .venv
mise exec -- pip install -r requirements.txt  # CadQuery + deps
```

`mise.toml` declares `_.python.venv = { path = ".venv", create = true }`, so a project-local virtualenv is created automatically and used by `mise exec`.

---

## Generate the model

```bash
mise exec -- python keyboard_plate.py
```

Writes `exports/keyboard_plate.{stl,step}` and prints the final bounding box. With defaults the plate is **~112 × 114 × 3 mm**, which fits comfortably on a Bambu Lab A1 Mini (180 × 180).

---

## Calibrating switch fit

FDM printers vary, and a 14.00 mm cutout from one printer is not 14.00 mm on another. Before printing the full plate, **print a small coupon and dial in the tolerance**:

```bash
mise exec -- python calibration.py
```

This produces `exports/calibration.{stl,step}` — a strip of five test cutouts at tolerances `0.05 / 0.10 / 0.15 / 0.20 / 0.25 mm`. Print the strip, dry-fit a Cherry MX switch in each hole, and find the smallest tolerance where the switch:

1. snaps in with a firm click,
2. doesn't rotate or wobble,
3. doesn't require force that risks cracking the plate.

Then set `SWITCH_CUTOUT_TOLERANCE` in `keyboard_plate.py` to that value and regenerate.

The default `0.15 mm` is a reasonable starting point for a well-tuned 0.4 mm nozzle on PLA.

---

## Tuning parameters

All design parameters live near the top of `keyboard_plate.py`:

| Parameter | Default | Meaning |
| --- | --- | --- |
| `KEY_SPACING_X` / `KEY_SPACING_Y` | `19.05` | Standard MX key pitch (mm). |
| `SWITCH_CUTOUT` | `14.0` | Nominal Cherry MX cutout side (mm). |
| `SWITCH_CUTOUT_TOLERANCE` | `0.15` | Added to each side. Tune via `calibration.py`. |
| `PLATE_THICKNESS` | `3.0` | Plate Z height (mm). MX clips expect ~1.5 mm; 3.0 mm is rigid for prototypes — drop to 1.5 mm if you want clip retention. |
| `PLATE_MARGIN` | `8.0` | Border around the outermost cutouts (mm). |
| `CORNER_RADIUS` | `6.0` | Outer corner fillet (mm). |
| `COLUMN_STAGGER` | `[0, 4, 7, 4, 0]` | Per-column Y offset (mm), pinky → ... → outer-index. |
| `THUMB_OFFSET_X / Y` | `1.5*KEY_SPACING_X`, `-1.4*KEY_SPACING_Y` | Origin of the thumb cluster, relative to the bottom-left key. |
| `THUMB_POSITIONS` | shallow inward arc | Per-thumb `(x, y, rotation_deg)`. |
| `MOUNT_HOLE_DIAMETER` | `3.2` | M3 clearance hole (mm). |
| `MOUNT_MARGIN` | `6.0` | Distance from corner to hole center (mm). |

### Common tweaks

- **Switches too tight**: bump `SWITCH_CUTOUT_TOLERANCE` (`0.20`, `0.25`).
- **Different stagger**: edit `COLUMN_STAGGER` (one entry per column).
- **Move the thumb cluster**: edit `THUMB_OFFSET_X / Y` or individual `THUMB_POSITIONS`.
- **Thinner plate (clip retention)**: set `PLATE_THICKNESS = 1.5`.

After editing, re-run `mise exec -- python keyboard_plate.py`.

---

## Inspecting the output

Pick whichever workflow is least friction for you:

| Tool | Notes |
| --- | --- |
| `viewstl.com` | Drag-and-drop STL in the browser. Zero install — fastest sanity check. |
| **f3d** (`apt install f3d`) | Lightweight native STL/STEP viewer. |
| **MeshLab** (`apt install meshlab`) | Heavier mesh inspector — useful for measuring. |
| **FreeCAD** (`apt install freecad`) | Opens the STEP file. Best for measuring exact distances and verifying parametric intent. |
| **Bambu Studio / OrcaSlicer** | The closest thing to "will this print" — load the STL and slice. Watch for warnings about thin walls, unsupported areas, or build-plate overflow. |
| **OCP CAD Viewer** (VS Code) | Live preview while editing the script. Install: `mise exec -- pip install ocp_vscode`, then call `show(model)` from your script. |

For numerical sanity checks, `keyboard_plate.py` already prints the bounding box on every run.

---

## Print settings (Bambu Lab A1 Mini, PLA)

- Layer height: 0.2 mm
- Wall loops: 3
- Infill: 20–30 %
- Top/bottom layers: default
- Supports: off — the plate prints flat on the bed, holes facing up

The single-side prototype fits comfortably within the 180 × 180 mm build area.

---

## Validation checklist

After regenerating the model, verify:

- [ ] Fits inside 180 × 180 × 180 mm (bbox printed by the script)
- [ ] Plate thickness is 3 mm (or your override)
- [ ] Switch cutouts are through-holes
- [ ] All 18 keys present (15 main + 3 thumb)
- [ ] Column stagger visually matches `COLUMN_STAGGER`
- [ ] 4 mounting holes near the corners
- [ ] Both `keyboard_plate.stl` and `keyboard_plate.step` regenerated

---

## Roadmap

The code is intentionally modular so the following can layer on later:

- mirrored right-hand side
- bottom case + screw bosses
- tenting legs
- Pro Micro / RP2040 footprint
- TRRS / USB cutouts
- rotary encoder, OLED, trackball mounts
- PCB reference layout
