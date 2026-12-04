"""Room-by-room furniture plans drawn to scale, laid out in a grid in one SVG.

It's a furnishing plan, not an architectural plan: each room is drawn on its own,
because properties connect their rooms in different ways.
"""
from __future__ import annotations

from html import escape

from .models import Aesthetic, Arrangement, Property, Room

FILL = {"fixed": "#E4E0DA", "default": "#DCD2C4", "bed": "#E8DFD3", "bunk_bed": "#E8DFD3", "daybed": "#E8DFD3",
        "sofa": "#CFC3B1", "sleeper_sofa": "#CFC3B1", "sectional": "#CFC3B1", "tv": "#2E2C29"}
SCALE = 1.6
GAP = 50


def _ft(v: float) -> str:
    return f"{int(v // 12)}'{int(v % 12)}\"" if v % 12 else f"{int(v // 12)}'"


def _room_svg(room: Room, ox: float, oy: float, accent: str) -> list[str]:
    W, L = room.width * SCALE, room.length * SCALE
    Y = lambda y: oy + L - y * SCALE  # far wall at top
    out = [f'<text x="{ox}" y="{oy - 10}" font-size="13" fill="#2E2C29">{escape(room.name)} · {_ft(room.width)} x {_ft(room.length)}</text>']
    if room.rug_zone:
        x, y, w, d = room.rug_zone
        out.append(f'<rect x="{ox + x * SCALE}" y="{Y(y + d)}" width="{w * SCALE}" height="{d * SCALE}" fill="{accent}" '
                   f'fill-opacity="0.18" stroke="{accent}" stroke-dasharray="4 3"/>')
    for f in sorted(room.furniture, key=lambda f: f.elevated):
        fill = FILL["fixed"] if f.fixed else FILL.get(f.kind, FILL["default"])
        x, y = ox + f.x * SCALE, Y(f.y + f.d)
        dash = ' stroke-dasharray="3 2"' if f.fixed else ""
        out.append(f'<rect x="{x}" y="{y}" width="{f.w * SCALE}" height="{f.d * SCALE}" rx="2" fill="{fill}" '
                   f'stroke="#2E2C29" stroke-width="0.8"{dash}/>')
        label = f.size.replace("-", "/") if f.size else f.kind.replace("_", " ")
        if f.kind != "tv" and f.w * SCALE >= len(label) * 4.6 and f.d * SCALE >= 14:
            out.append(f'<text x="{x + f.w * SCALE / 2}" y="{y + f.d * SCALE / 2 + 3}" text-anchor="middle" font-size="8" '
                       f'fill="#5d554b">{label}</text>')
    out.append(f'<rect x="{ox}" y="{oy}" width="{W}" height="{L}" fill="none" stroke="#2E2C29" stroke-width="3"/>')
    for o in room.openings:
        col = "#8FA3AD" if o.kind in ("window", "slider") else "#F7F4EF"
        if o.wall in ("near", "far"):
            yy = oy + L if o.wall == "near" else oy
            out.append(f'<line x1="{ox + o.offset * SCALE}" y1="{yy}" x2="{ox + (o.offset + o.width) * SCALE}" y2="{yy}" '
                       f'stroke="{col}" stroke-width="5"/>')
        else:
            xx = ox if o.wall == "left" else ox + W
            out.append(f'<line x1="{xx}" y1="{Y(o.offset)}" x2="{xx}" y2="{Y(o.offset + o.width)}" stroke="{col}" stroke-width="5"/>')
    return out


def render_svg(prop: Property, arr: Arrangement, aesthetic: Aesthetic | None = None, max_row_w: float = 1100) -> str:
    accent = next((s.hex for s in aesthetic.palette if s.role in ("accent", "pop")), "#A9BEC4") if aesthetic else "#A9BEC4"
    body, x, y, row_h, width = [], GAP, GAP + 64, 0.0, 0.0
    for room in arr.rooms:
        w, l = room.width * SCALE, room.length * SCALE
        if x + w > max_row_w and x > GAP:
            x, y, row_h = GAP, y + row_h + GAP + 20, 0
        body += _room_svg(room, x, y, accent)
        x += w + GAP
        row_h = max(row_h, l)
        width = max(width, x)
    height = y + row_h + GAP
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" viewBox="0 0 {width} {height}" font-family="Jost, Helvetica, sans-serif">'
            f'<rect width="{width}" height="{height}" fill="#F7F4EF"/>'
            f'<text x="{GAP}" y="{GAP}" font-size="18" fill="#2E2C29">{escape(prop.name)} · {escape(arr.name)} · sleeps {arr.sleeps}</text>'
            f'<text x="{GAP}" y="{GAP + 18}" font-size="11" fill="#8a8177">Room-by-room furniture plan, to scale. Blue = windows, '
            f'dashed = built-in, shaded = rug zone.</text>')
    return head + "".join(body) + "</svg>"
