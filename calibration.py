"""Switch-fit calibration coupon.

A strip of MX cutouts at varying tolerances. Print, dry-fit your
switches, and use the result to set SWITCH_CUTOUT_TOLERANCE in
keyboard_plate.py.
"""

from __future__ import annotations

import cadquery as cq

from keyboard_plate import (
    EXPORT_DIR,
    PLATE_THICKNESS,
    SWITCH_CUTOUT,
    export,
    through_cut,
)

TOLERANCES_MM = [0.05, 0.10, 0.15, 0.20, 0.25]
COUPON_PITCH = 22.0
COUPON_MARGIN = 8.0
COUPON_FILLET = 3.0


def build_coupon() -> cq.Workplane:
    n = len(TOLERANCES_MM)
    width = (n - 1) * COUPON_PITCH + 2 * COUPON_MARGIN + SWITCH_CUTOUT
    height = SWITCH_CUTOUT + 2 * COUPON_MARGIN

    plate = (
        cq.Workplane("XY")
        .rect(width, height)
        .extrude(PLATE_THICKNESS)
        .edges("|Z")
        .fillet(COUPON_FILLET)
    )

    start_x = -((n - 1) * COUPON_PITCH) / 2.0
    for i, tol in enumerate(TOLERANCES_MM):
        side = SWITCH_CUTOUT + tol
        sketch = cq.Workplane("XY").rect(side, side)
        plate = through_cut(plate, sketch, start_x + i * COUPON_PITCH, 0.0)
    return plate



if __name__ == "__main__":
    model = build_coupon()
    export(model, name="calibration")
    bb = model.val().BoundingBox()
    print(f"Tolerances (mm): {TOLERANCES_MM}")
    print(f"Coupon: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm")
    print(f"Out:    {EXPORT_DIR}/calibration.{{stl,step}}")
