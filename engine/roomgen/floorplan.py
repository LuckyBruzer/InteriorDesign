"""Top-down floor plan SVG drawn to scale from a layout arrangement."""
from __future__ import annotations

from .models import Aesthetic, Arrangement, Layout

COLORS = {"bed": "#E8DFD3", "desk": "#D8CDBE", "chair": "#C9BBA8", "dresser": "#D2C5B3",
          "wardrobe": "#BFB09C", "nightstand": "#D8CDBE", "shelf": "#D8CDBE"}


def render_svg(layout: Layout, arr: Arrangement, aesthetic: Aesthetic | None = None, scale: float = 3.0) -> str:
    pad = 40
    W, L = layout.width * scale, layout.length * scale
    accent = next((s.hex for s in aesthetic.palette if s.role in ("accent", "pop")), "#A9BEC4") if aesthetic else "#A9BEC4"
    # Flip y so the window (far wall) is at the top of the drawing
    Y = lambda y: pad + L - y * scale
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W + 2 * pad} {L + 2 * pad + 30}" '
           f'font-family="Jost, Helvetica, sans-serif" font-size="11">',
           f'<rect x="0" y="0" width="{W + 2 * pad}" height="{L + 2 * pad + 30}" fill="#F7F4EF"/>']
    # rug zone
    ox, oy, ow, od = arr.open_floor
    out.append(f'<rect x="{pad + ox * scale}" y="{Y(oy + od)}" width="{ow * scale}" height="{od * scale}" '
               f'fill="{accent}" fill-opacity="0.18" stroke="{accent}" stroke-dasharray="4 3"/>')
    for f in sorted(arr.furniture, key=lambda f: f.elevated):
        x, y = pad + f.x * scale, Y(f.y + f.d)
        lofted = f.elevated >= 54
        out.append(f'<rect x="{x}" y="{y}" width="{f.w * scale}" height="{f.d * scale}" rx="2" '
                   f'fill="{COLORS.get(f.kind, "#ddd")}" fill-opacity="{0.35 if f.elevated > 0 else 0.95}" '
                   f'stroke="#2E2C29" stroke-width="{1 if not lofted else 1.5}" '
                   f'{"stroke-dasharray=\"6 3\"" if lofted else ""}/>')
        label = f.id + (" (loft)" if lofted else "")
        out.append(f'<text x="{x + f.w * scale / 2}" y="{y + f.d * scale / 2 + (10 if lofted else 0)}" '
                   f'text-anchor="middle" fill="#2E2C29">{label}</text>')
    # walls
    out.append(f'<rect x="{pad}" y="{pad}" width="{W}" height="{L}" fill="none" stroke="#2E2C29" stroke-width="5"/>')
    for o in layout.openings:
        col = {"window": "#8FA3AD", "door": "#F7F4EF", "bath_door": "#F7F4EF", "closet": "#F7F4EF"}[o.kind]
        if o.wall in ("door", "window"):
            yy = pad + L if o.wall == "door" else pad
            out.append(f'<line x1="{pad + o.offset * scale}" y1="{yy}" x2="{pad + (o.offset + o.width) * scale}" '
                       f'y2="{yy}" stroke="{col}" stroke-width="7"/>')
            out.append(f'<text x="{pad + (o.offset + o.width / 2) * scale}" y="{yy + (20 if o.wall == "door" else -10)}" '
                       f'text-anchor="middle" fill="#6b6359">{o.kind.replace("_", " ")}</text>')
        else:
            xx = pad if o.wall == "left" else pad + W
            out.append(f'<line x1="{xx}" y1="{Y(o.offset)}" x2="{xx}" y2="{Y(o.offset + o.width)}" '
                       f'stroke="{col}" stroke-width="7"/>')
            out.append(f'<text x="{xx - 8}" y="{Y(o.offset + o.width / 2)}" text-anchor="end" fill="#6b6359">bath</text>')
    ft = lambda v: f"{int(v // 12)}'{int(v % 12)}\"" if v % 12 else f"{int(v // 12)}'"
    out.append(f'<text x="{pad + W / 2}" y="{L + 2 * pad + 22}" text-anchor="middle" font-size="13" fill="#2E2C29">'
               f'{layout.name} · {arr.name} · {ft(layout.width)} x {ft(layout.length)} · dashed = lofted / rug zone</text>')
    out.append("</svg>")
    return "\n".join(out)
