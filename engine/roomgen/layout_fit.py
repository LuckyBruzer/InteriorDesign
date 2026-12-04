"""Derive product sizes from room geometry so every shopping list actually fits.

Everything here is pure geometry on the Property/Room data (inches).
"""
from __future__ import annotations

import math

from .models import Arrangement, Furniture, Room

# Standard US rug sizes in inches (short side, long side)
RUG_SIZES = [(36, 60, "3x5"), (48, 72, "4x6"), (60, 84, "5x7"), (60, 96, "5x8"),
             (72, 108, "6x9"), (96, 120, "8x10"), (108, 144, "9x12"), (120, 168, "10x14")]
MATTRESS = {"twin": (38, 75), "full": (54, 75), "queen": (60, 80), "king": (76, 80)}
SLEEPERS = {"twin": 1, "full": 2, "queen": 2, "king": 2, "twin-twin": 2, "twin-full": 3}
TV_SIZES = [43, 50, 55, 65, 75]
SLEEP_KINDS = {"bed", "bunk_bed", "daybed", "sleeper_sofa"}
SEAT_KINDS = {"dining_chair": 1, "dining_bench": 3, "bar_stool": 1}


def sleepers(f: Furniture) -> int:
    return SLEEPERS.get(f.size or "", 0) if f.kind in SLEEP_KINDS else 0


def mattresses(f: Furniture) -> list[str]:
    """Mattress sizes a sleeping piece needs (bunks need two; sleeper sofas include their own)."""
    if f.kind == "bunk_bed":
        return {"twin-twin": ["twin", "twin"], "twin-full": ["twin", "full"]}[f.size]
    if f.kind in ("bed", "daybed"):
        return [f.size]
    return []


def arrangement_sleeps(arr: Arrangement) -> int:
    return sum(sleepers(f) for r in arr.rooms for f in r.furniture)


def _largest_rug(max_short: float, max_long: float, min_short: float = 0) -> tuple | None:
    best = None
    for s, l, label in RUG_SIZES:
        if s <= max_short and l <= max_long and s >= min_short:
            best = (s, l, label)
    return best


def fit_rug(room: Room) -> dict | None:
    if room.kind == "bath" or room.kind == "kitchen":
        return None
    beds = [f for f in room.furniture if f.kind in ("bed",) and f.size in ("queen", "king", "full")]
    if room.rug_zone:  # living/outdoor seating group: rug sized to the zone
        _, _, w, d = room.rug_zone
        r = _largest_rug(min(w, d), max(w, d))
    elif beds:  # bedroom: rug extends ~18-24in past each side of the bed and leaves 12in+ of floor at the walls
        bed = beds[0]
        bed_w = min(bed.w, bed.d)
        r = _largest_rug(min(room.width, room.length) - 24, max(room.width, room.length) - 24, min_short=bed_w + 24) \
            or _largest_rug(min(room.width, room.length) - 24, max(room.width, room.length) - 24)
    else:  # twin/bunk rooms: rug in the floor space between the beds
        r = _largest_rug(min(room.width, room.length) - 60, max(room.width, room.length) - 48)
    if not r:
        return None
    s, l, label = r
    return {"size": label, "inches": [s, l]}


def fit_tv(room: Room) -> int | None:
    tv = next((f for f in room.furniture if f.kind == "tv"), None)
    seat = next((f for f in room.furniture if f.kind in ("sofa", "sleeper_sofa")), None)
    if not tv or not seat:
        return None
    dx = abs((tv.x + tv.w / 2) - (seat.x + seat.w / 2))
    dy = abs((tv.y + tv.d / 2) - (seat.y + seat.d / 2))
    distance = max(dx, dy)  # inches, eye to screen along the main axis
    ideal = distance / 1.5  # ~1.5x screen diagonal viewing distance for 4K
    return max([s for s in TV_SIZES if s <= ideal + 5] or [TV_SIZES[0]])


def window_specs(room: Room) -> list[dict]:
    out = []
    for o in room.openings:
        if o.kind not in ("window", "slider"):
            continue
        hang = room.ceiling - 4 if room.ceiling <= 120 else 108
        panel = min([84, 96, 108, 120], key=lambda p: abs(p - hang))
        rod = o.width + 24
        panels = max(2, math.ceil(rod * 1.75 / 52))  # 52in retail panels with ~1.75x fullness
        panels += panels % 2  # keep pairs
        out.append({"width_in": o.width, "rod_span_in": rod, "panel_length_in": panel, "panels": panels})
    return out


def room_fit(room: Room) -> dict:
    sofa = next((f for f in room.furniture if f.kind in ("sofa", "sleeper_sofa")), None)
    bed = next((f for f in room.furniture if f.kind == "bed"), None)
    beds = [f for f in room.furniture if f.kind in SLEEP_KINDS and f.kind != "sleeper_sofa"]
    seats = sum(SEAT_KINDS.get(f.kind, 0) for f in room.furniture if f.kind != "bar_stool")
    return {
        "name": room.name,
        "kind": room.kind,
        "ft": [round(room.width / 12, 1), round(room.length / 12, 1)],
        "sqft": round(room.width * room.length / 144),
        "rug": fit_rug(room),
        "windows": window_specs(room),
        "tv_in": fit_tv(room),
        "art_sofa_max_in": round(max(sofa.w, sofa.d) * 2 / 3) if sofa else None,
        "art_bed_max_in": round(min(bed.w, bed.d) * 2 / 3) if bed else None,
        "dining_seats": seats,
        "counter_stools": sum(1 for f in room.furniture if f.kind == "bar_stool"),
        "sleeps": sum(sleepers(f) for f in room.furniture),
        "mattresses": [m for f in beds for m in mattresses(f)],
        "nightstands": sum(1 for f in room.furniture if f.kind == "nightstand"),
        "has_tub": any(f.kind == "tub" for f in room.furniture),
        "has_bunk": any(f.kind == "bunk_bed" for f in room.furniture),
        "has_luggage_rack": any(f.kind == "luggage_rack" for f in room.furniture),
        "has_outdoor_dining": any(f.kind == "outdoor_dining_table" for f in room.furniture),
    }


def compute_fit(arr: Arrangement) -> dict:
    rooms = {r.id: room_fit(r) for r in arr.rooms}
    return {
        "sleeps": arrangement_sleeps(arr),
        "bedrooms": sum(1 for r in arr.rooms if r.kind in ("bedroom", "loft")),
        "baths": sum(1 for r in arr.rooms if r.kind == "bath"),
        "windows": sum(len(f["windows"]) for f in rooms.values()),
        "dining_seats": sum(f["dining_seats"] for f in rooms.values() if f["kind"] != "outdoor"),
        "rooms": rooms,
    }
