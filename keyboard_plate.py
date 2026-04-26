"""Moonlander-inspired single-side keyboard plate.

5x3 main matrix + 3-key thumb cluster (18 keys total) with Cherry MX
cutouts, column stagger, and corner mounting holes. Outputs STL + STEP.
"""

from __future__ import annotations

import math
from pathlib import Path

import cadquery as cq

# --- Parameters ---

KEY_SPACING_X = 19.05
KEY_SPACING_Y = 19.05

SWITCH_CUTOUT = 14.0
SWITCH_CUTOUT_TOLERANCE = 0.15
MX_CUTOUT_SIZE = SWITCH_CUTOUT + SWITCH_CUTOUT_TOLERANCE

PLATE_THICKNESS = 3.0
PLATE_MARGIN = 8.0
CORNER_RADIUS = 6.0

NUM_COLS = 5
NUM_ROWS = 3
COLUMN_STAGGER = [0.0, 4.0, 7.0, 4.0, 0.0]  # pinky → outer-index

THUMB_OFFSET_X = 1.5 * KEY_SPACING_X
THUMB_OFFSET_Y = -1.4 * KEY_SPACING_Y

# (x, y, rotation_deg) — gentle inward arc
THUMB_POSITIONS: list[tuple[float, float, float]] = [
    (THUMB_OFFSET_X + 0 * KEY_SPACING_X, THUMB_OFFSET_Y + 0.0, -10.0),
    (THUMB_OFFSET_X + 1 * KEY_SPACING_X, THUMB_OFFSET_Y - 3.0,  -5.0),
    (THUMB_OFFSET_X + 2 * KEY_SPACING_X, THUMB_OFFSET_Y - 6.0,   0.0),
]

MOUNT_HOLE_DIAMETER = 3.2
MOUNT_MARGIN = 6.0

EXPORT_DIR = Path(__file__).parent / "exports"

KeyPos = tuple[float, float, float]
Bounds = tuple[float, float, float, float]

# --- Layout ---

def main_key_positions() -> list[KeyPos]:
    return [
        (col * KEY_SPACING_X, row * KEY_SPACING_Y + COLUMN_STAGGER[col], 0.0)
        for col in range(NUM_COLS)
        for row in range(NUM_ROWS)
    ]


def all_key_positions() -> list[KeyPos]:
    return main_key_positions() + list(THUMB_POSITIONS)


def plate_bounds(positions: list[KeyPos], margin: float) -> Bounds:
    # Half-diagonal of a rotated cutout, so the bounds hold even for
    # the rotated thumb keys.
    diag = (MX_CUTOUT_SIZE / 2.0) * math.sqrt(2)
    xs = [p[0] for p in positions]
    ys = [p[1] for p in positions]
    return (
        min(xs) - diag - margin, max(xs) + diag + margin,
        min(ys) - diag - margin, max(ys) + diag + margin,
    )

# --- Geometry ---

def through_cut(
    plate: cq.Workplane,
    sketch: cq.Workplane,
    x: float, y: float,
    rotation_deg: float = 0.0,
    thickness: float = PLATE_THICKNESS,
) -> cq.Workplane:
    """Subtract `sketch` extruded clean through `plate` at (x, y), optionally rotated about Z."""
    overshoot = 1.0
    cutter = sketch.extrude(thickness + 2 * overshoot).translate((0.0, 0.0, -overshoot))
    if rotation_deg:
        cutter = cutter.rotate((0, 0, 0), (0, 0, 1), rotation_deg)
    return plate.cut(cutter.translate((x, y, 0.0)))


def make_plate(bounds: Bounds) -> cq.Workplane:
    x_min, x_max, y_min, y_max = bounds
    cx, cy = (x_min + x_max) / 2.0, (y_min + y_max) / 2.0
    return (
        cq.Workplane("XY")
        .center(cx, cy)
        .rect(x_max - x_min, y_max - y_min)
        .extrude(PLATE_THICKNESS)
        .edges("|Z")
        .fillet(CORNER_RADIUS)
    )


def _square_sketch(side: float) -> cq.Workplane:
    return cq.Workplane("XY").rect(side, side)


def _circle_sketch(diameter: float) -> cq.Workplane:
    return cq.Workplane("XY").circle(diameter / 2.0)


def cut_switch_holes(plate: cq.Workplane, positions: list[KeyPos]) -> cq.Workplane:
    for x, y, rot in positions:
        plate = through_cut(plate, _square_sketch(MX_CUTOUT_SIZE), x, y, rot)
    return plate


def cut_mounting_holes(plate: cq.Workplane, bounds: Bounds) -> cq.Workplane:
    x_min, x_max, y_min, y_max = bounds
    m = MOUNT_MARGIN
    for x, y in [
        (x_min + m, y_min + m), (x_max - m, y_min + m),
        (x_min + m, y_max - m), (x_max - m, y_max - m),
    ]:
        plate = through_cut(plate, _circle_sketch(MOUNT_HOLE_DIAMETER), x, y)
    return plate

# --- Build & export ---

def build_model() -> cq.Workplane:
    positions = all_key_positions()
    bounds = plate_bounds(positions, PLATE_MARGIN)
    plate = make_plate(bounds)
    plate = cut_switch_holes(plate, positions)
    return cut_mounting_holes(plate, bounds)


def export(model: cq.Workplane, name: str = "keyboard_plate") -> None:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(model, str(EXPORT_DIR / f"{name}.stl"))
    cq.exporters.export(model, str(EXPORT_DIR / f"{name}.step"))


if __name__ == "__main__":
    model = build_model()
    export(model)
    bb = model.val().BoundingBox()
    print(f"Keys:  {len(all_key_positions())}")
    print(f"Plate: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm")
    print(f"Out:   {EXPORT_DIR}/keyboard_plate.{{stl,step}}")
