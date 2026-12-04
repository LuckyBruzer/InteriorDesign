"""Build a sized, styled, affiliate-ready shopping list for a whole property.

Lines come from four places:
  1. furniture:    one line per piece placed in each room (identical pieces are combined)
  2. bed_kit:      for every bed: mattress, encasements, 3 sheet sets, duvet, pillows
  3. room_kits:    accessories for each room type (rugs sized to the room, curtains per window...)
  4. property_kit: safety, tech, towels per guest and turnover essentials

Each line has a spec (what fits), a style direction (what it should look like),
a retailer search query and affiliate search links. Put a curated SKU in
product_url and it takes priority.

Affiliate tags come from the environment so none are committed: AMAZON_ASSOC_TAG.
"""
from __future__ import annotations

import os
from collections import Counter
from urllib.parse import quote_plus

from .loader import Catalog
from .layout_fit import MATTRESS, mattresses
from .models import Aesthetic, Arrangement, CatalogItem, Furniture, ShoppingItem, VariantChoices

LINK_TEMPLATES = {
    "amazon": "https://www.amazon.com/s?k={q}&tag={amazon_tag}",
    "wayfair": "https://www.wayfair.com/keyword.php?keyword={q}",
    "target": "https://www.target.com/s?searchTerm={q}",
    "article": "https://www.article.com/search?q={q}",
    "westelm": "https://www.westelm.com/search/results.html?words={q}",
    "crate": "https://www.crateandbarrel.com/search?query={q}",
    "etsy": "https://www.etsy.com/search?q={q}",
}
RETAILERS = {
    ("Furniture", "save"): ["wayfair", "amazon", "target"],
    ("Furniture", "mid"): ["wayfair", "article", "amazon"],
    ("Furniture", "splurge"): ["westelm", "crate", "article"],
    ("default", "save"): ["amazon", "target"],
    ("default", "mid"): ["amazon", "wayfair", "target"],
    ("default", "splurge"): ["crate", "westelm", "amazon"],
}
WALL_EXTRA = ["etsy"]


# ------------------------------------------------------------------ helpers
def _links(q: str, zone: str, tier: str) -> dict[str, str]:
    tag = os.environ.get("AMAZON_ASSOC_TAG", "YOURTAG-20")
    keys = RETAILERS.get((zone, tier)) or RETAILERS[("default", tier)]
    if zone in ("Walls", "Statement"):
        keys = keys + WALL_EXTRA
    return {k: LINK_TEMPLATES[k].format(q=quote_plus(q), amazon_tag=tag) for k in keys}


def _style(item: CatalogItem, a: Aesthetic, v: VariantChoices, room_id: str | None) -> str:
    base = next((s.name for s in a.palette if s.role == "base"), a.palette[0].name)
    metal = next((s.name for s in a.palette if s.role == "metal"), "black metal").lower()
    key = item.style_key
    if key is None:
        return "Functional: choose on quality, durability and fit"
    return {
        "sofa": v.sofa,
        "bed_style": v.bed_style,
        "bedding": v.bedding.get(room_id or "", next(iter(v.bedding.values()), "")),
        "focal_wall": v.focal_wall,
        "rug": v.rug,
        "lighting": v.lighting,
        "art": v.art,
        "signature": v.signature,
        "outdoor": v.outdoor,
        "decor": ", ".join(v.decor),
        "accent": f"{v.accent} and {base}, {a.patterns[0]}",
        "textile": f"{a.textiles[0]} in {v.accent} or {base}",
        "material": f"{_wood(a)} with {metal} accents",
    }.get(key, a.name)


WOODS = ("oak", "walnut", "wood", "teak", "ash", "mango", "mesquite", "pine", "birch", "maple")


def _wood(a: Aesthetic) -> str:
    return next((m for m in a.materials if any(w in m.lower() for w in WOODS)), a.materials[0])


def _query(item: CatalogItem, style: str, spec_hint: str) -> str:
    if item.style_key is None:
        return f"{spec_hint} {item.base_query}".strip()
    stop = {"with", "and", "the", "a", "an", "in", "of", "or", "as", "at", "to", "on", "by", "for", "its", "every"}
    words = [w.strip(",.;:()/") for w in style.lower().split()]
    words = [w for w in words if w and w not in stop and not w.isdigit()][:6]
    return " ".join(dict.fromkeys(f"{spec_hint} {item.base_query}".split() + words)).strip()


def _dims(f: Furniture) -> str:
    long_, short = max(f.w, f.d), min(f.w, f.d)
    return f'about {long_:.0f}"W x {short:.0f}"D x {f.h:.0f}"H'


def _qty(rule: str, ctx: dict) -> int:
    if rule.isdigit():
        return int(rule)
    name, n = rule.split(":")
    n = int(n)
    return {
        "per_sleeps": ctx.get("sleeps", 0) * n,
        "per_window": ctx.get("windows", 0) * n,
        "per_panel": ctx.get("panels", 0) * n,
        "per_bed": n,
        "per_sleeper": ctx.get("sleepers", 0) * n,
        "per_nightstand": ctx.get("nightstands", 0) * n,
        "per_bunk_mattress": ctx.get("bunk_mattresses", 0) * n,
        "per_bedroom_plus": ctx.get("bedrooms", 0) + n,
    }[name]


def _when_ok(item: CatalogItem, rf: dict) -> bool:
    return {
        None: True,
        "bunk": rf.get("has_bunk"),
        "not_bunk": not rf.get("bunk_mattress"),
        "tub": rf.get("has_tub"),
        "no_luggage_rack": not rf.get("has_luggage_rack"),
        "outdoor_dining": rf.get("has_outdoor_dining"),
    }.get(item.when, True)


def _spec(item: CatalogItem, f: Furniture | None, rf: dict, fit: dict, mattress: str | None = None) -> str:
    match item.size_rule:
        case "dims":
            return _dims(f) if f else ""
        case "bed":
            return f"{f.size.replace('-', '-over-')} size, footprint {_dims(f)}" if f else ""
        case "mattress":
            if mattress:
                w, l = MATTRESS[mattress]
                return f"{mattress.capitalize()} ({w}x{l}in)"
            return ""
        case "tv":
            return f'{rf.get("tv_in") or 55}" 4K smart TV, sized for the viewing distance, plus a tilting wall mount'
        case "rug":
            r = rf.get("rug")
            return f"{r['size']} ft ({r['inches'][0]}x{r['inches'][1]}in)" if r else ""
        case "curtains":
            w = rf["windows"][0] if rf.get("windows") else None
            if not w:
                return ""
            n = sum(x["panels"] for x in rf["windows"])
            return (f"{n} panels, 50-54in wide x {w['panel_length_in']}in long, for {len(rf['windows'])} window(s); "
                    "hang the rod near the ceiling")
        case "rod":
            w = rf["windows"][0] if rf.get("windows") else None
            return f"Adjustable to at least {w['rod_span_in']}in (window plus 12in each side)" if w else ""
        case "art_sofa":
            return f"About {rf.get('art_sofa_max_in')}in wide in total (2/3 of the sofa), one large piece or a pair"
        case "art_bed":
            return f"About {rf.get('art_bed_max_in') or 40}in wide in total (2/3 of the bed width)"
        case "place_settings":
            return f"Service for at least {fit['sleeps'] * 2} (two per guest)"
    return ""


def _line(item, room_name, qty, spec, style, tier, f=None, mattress=None) -> ShoppingItem:
    hint = (mattress or (f.size if f is not None and f.size else "")) or ""
    hint = {"twin-twin": "twin over twin", "twin-full": "twin over full"}.get(hint, hint)
    q = _query(item, style, hint)
    return ShoppingItem(
        item_id=item.id, room=room_name, zone=item.zone, name=item.name, qty=qty, spec=spec,
        style_direction=style, search_query=q, price_range=item.price[tier], links=_links(q, item.zone, tier),
        rules=item.rules,
    )


# --------------------------------------------------------------------- main
def build_list(arr: Arrangement, a: Aesthetic, v: VariantChoices, fit: dict, cat: Catalog,
               tier: str = "mid") -> tuple[list[ShoppingItem], list[float]]:
    items: list[ShoppingItem] = []
    for room in arr.rooms:
        rf = fit["rooms"][room.id]
        # 1. furniture: combine identical pieces (same kind, footprint, size)
        groups = Counter((f.kind, round(f.w), round(f.d), f.size) for f in room.furniture if not f.fixed)
        seen = set()
        for f in room.furniture:
            key = (f.kind, round(f.w), round(f.d), f.size)
            if f.fixed or key in seen or f.kind not in cat.furniture:
                continue
            seen.add(key)
            item = cat.furniture[f.kind]
            items.append(_line(item, room.name, groups[key], _spec(item, f, rf, fit),
                               _style(item, a, v, room.id), tier, f=f))
        # 2. bed kits: one per mattress
        for f in room.furniture:
            for m in mattresses(f):
                ctx = {"sleepers": 2 if m in ("full", "queen", "king") else 1}
                bunk = f.kind == "bunk_bed"
                for item in cat.bed_kit:
                    if not _when_ok(item, {**rf, "bunk_mattress": bunk}):
                        continue
                    items.append(_line(item, room.name, _qty(item.qty_rule, ctx), _spec(item, f, rf, fit, mattress=m),
                                       _style(item, a, v, room.id), tier, mattress=m))
            if f.kind == "sleeper_sofa":  # sleeper sofas still need linens and pillows
                for item in cat.bed_kit:
                    if item.id in ("sheets", "pillows", "pillow-protectors", "mattress-protector"):
                        q = {"sheets": 2, "pillows": 2, "pillow-protectors": 2, "mattress-protector": 1}[item.id]
                        items.append(_line(item, room.name, q, (_spec(item, f, rf, fit, mattress="queen") + " for the sleeper sofa").strip()
                                           if item.size_rule else "For the sleeper sofa",
                                           _style(item, a, v, room.id), tier, mattress="queen"))
        # 3. room kit
        ctx = {"windows": len(rf["windows"]), "panels": sum(w["panels"] for w in rf["windows"]), "nightstands": rf["nightstands"], "sleeps": fit["sleeps"],
               "bunk_mattresses": sum(2 for f in room.furniture if f.kind == "bunk_bed")}
        for item in cat.room_kits.get(room.kind, []):
            if not _when_ok(item, rf):
                continue
            if item.size_rule == "rug" and not rf.get("rug"):
                continue
            if item.size_rule in ("curtains", "rod") and not rf["windows"]:
                continue
            qty = _qty(item.qty_rule, ctx)
            if qty <= 0:
                continue
            items.append(_line(item, room.name, qty, _spec(item, None, rf, fit), _style(item, a, v, room.id), tier))
    # 4. whole-home kit
    pctx = {"sleeps": fit["sleeps"], "bedrooms": fit["bedrooms"]}
    for item in cat.property_kit:
        items.append(_line(item, "Whole home", _qty(item.qty_rule, pctx), _spec(item, None, {}, fit),
                           _style(item, a, v, None), tier))
    lo = sum(i.price_range[0] * i.qty for i in items)
    hi = sum(i.price_range[1] * i.qty for i in items)
    return items, [round(lo), round(hi)]
