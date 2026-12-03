"""Derive product sizes from room geometry so every shopping list actually fits.

Everything here is pure geometry on the Layout/Arrangement data (inches).
"""
from __future__ import annotations

import math

from .models import Arrangement, Furniture, Layout

# Standard US rug sizes in inches (w, d)
RUG_SIZES = [(36, 60, "3x5"), (48, 72, "4x6"), (60, 84, "5x7"), (60, 96, "5x8"),
             (72, 108, "6x9"), (96, 120, "8x10"), (108, 144, "9x12")]
RUG_MARGIN = -4  # negative: rugs may tuck up to 4in under bed frames/dressers on each side (standard styling)
LOFT_MIN = 54  # elevation at/above which a bed counts as lofted / top bunk
PEEL_STICK_ROLL_SQFT = 30.75  # typical 20.5in x 18ft roll


def occupants(layout: Layout) -> list[str]:
    return ["A", "B", "C"][: layout.occupants]


def bed_of(arr: Arrangement, occ: str) -> Furniture:
    return next(f for f in arr.furniture if f.kind == "bed" and f.occupant == occ)


def desk_of(arr: Arrangement, occ: str) -> Furniture | None:
    return next((f for f in arr.furniture if f.kind == "desk" and f.occupant == occ), None)


def bed_state(bed: Furniture) -> str:
    if bed.elevated >= LOFT_MIN:
        return "lofted"
    if bed.elevated > 0:
        return "raised"
    return "standard"


def fit_rug(open_floor) -> dict:
    _, _, w, d = open_floor
    aw, ad = w - 2 * RUG_MARGIN, d - 2 * RUG_MARGIN
    best = None
    for rw, rd, label in RUG_SIZES:
        if (rw <= aw and rd <= ad) or (rd <= aw and rw <= ad):
            best = (rw, rd, label)
    if best is None:
        return {"size": "runner 2x6", "inches": [24, 72], "orientation": "lengthwise"}
    rw, rd, label = best
    orient = "lengthwise" if (rd <= ad and rw <= aw) and d >= w else "crosswise"
    return {"size": label, "inches": [rw, rd], "orientation": orient}


def under_bed_clearance(bed: Furniture) -> float:
    if bed_state(bed) == "raised":
        return bed.elevated
    if bed_state(bed) == "standard":
        return 12.0  # frame at a low/mid setting; tell students to raise it
    return 0.0  # lofted: the furniture underneath uses the space


def compute_fit(layout: Layout, arr: Arrangement) -> dict:
    """Sizing facts for one layout + arrangement. Used for specs, prompts and QA."""
    win = layout.window()
    rug = fit_rug(arr.open_floor)
    per_occ = {}
    for occ in occupants(layout):
        bed = bed_of(arr, occ)
        desk = desk_of(arr, occ)
        state = bed_state(bed)
        top_bunk = any(f.kind == "bed" and f.occupant != occ and f.x == bed.x and f.y == bed.y
                       and f.elevated < bed.elevated for f in arr.furniture)
        bed_len = max(bed.w, bed.d)
        wall_h = layout.ceiling - (bed.elevated + bed.h)
        # Focal wall: the wall run beside the bed, bed length + 12in, from floor to ceiling
        focal_sqft = (bed_len + 12) * layout.ceiling / 144
        rolls = math.ceil(focal_sqft * 1.15 / PEEL_STICK_ROLL_SQFT)
        art_w = round(bed_len * 2 / 3)
        per_occ[occ] = {
            "bed_state": "top_bunk" if top_bunk else state,
            "bed_length_in": bed_len,
            "under_bed_clearance_in": under_bed_clearance(bed),
            "bed_skirt_drop_in": int(bed.elevated) if state == "raised" else 15,
            "wall_above_mattress_in": round(wall_h),
            "focal_wall_sqft": round(focal_sqft, 1),
            "wallpaper_rolls": rolls,
            "art_max_width_in": art_w,
            "art_recommendation": _art_layout(art_w, wall_h),
            "desk_width_in": max(desk.w, desk.d) if desk else None,
        }
    rod = (win.width + 24) if win else None
    any_loft = any(v["bed_state"] in ("lofted", "top_bunk") for v in per_occ.values())
    floor_sqft = round(arr.open_floor[2] * arr.open_floor[3] / 144)
    return {
        "room_ft": [round(layout.width / 12, 1), round(layout.length / 12, 1)],
        "room_sqft": round(layout.width * layout.length / 144),
        "open_floor_sqft": floor_sqft,
        "rug": rug,
        "window": {
            "width_in": win.width if win else None,
            "rod_span_in": rod,
            "panel_length_in": 95 if layout.ceiling >= 96 else 84,
            "panel_note": "Hang rod high and wide (12in past each side) so the window reads larger; "
                          "use 84in panels if a heater sits under the window, otherwise 95-96in to the floor.",
        },
        "any_lofted": any_loft,
        "seating": "two floor cushions or a pouf" if floor_sqft < 60 else "pouf plus a compact accent chair or floor lounger",
        "occupants": per_occ,
    }


def _art_layout(max_w: float, wall_h: float) -> str:
    if wall_h < 24:
        return "Low clearance: use a slim horizontal print or photo ledge, max 12in tall"
    if max_w >= 54:
        return "One 24x36in statement print, or a row of three 16x20in frames"
    if max_w >= 36:
        return "Two 16x20in frames side by side"
    return "One 18x24in print"
