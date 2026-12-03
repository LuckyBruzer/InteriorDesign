"""Build a sized, styled, affiliate-ready shopping list for a design.

Each product slot becomes a ShoppingItem with:
  - spec:            size facts from layout_fit (what fits this room)
  - style_direction: what it should look like (from the aesthetic and variant)
  - search_query:    retailer search string (sizes plus style words)
  - links:           affiliate search links. Swap in curated product URLs later
                     (product_url) without changing anything else.

Affiliate tags come from environment variables so none are committed:
  AMAZON_ASSOC_TAG, plus any IMPACT_* / SOVRN_* wrappers you add in LINK_TEMPLATES.
"""
from __future__ import annotations

import os
from urllib.parse import quote_plus

from .models import Aesthetic, Layout, ProductSlot, ShoppingItem, VariantChoices
from .layout_fit import occupants

LINK_TEMPLATES = {
    "amazon": "https://www.amazon.com/s?k={q}&tag={amazon_tag}",
    "target": "https://www.target.com/s?searchTerm={q}",
    "wayfair": "https://www.wayfair.com/keyword.php?keyword={q}",
    "pbteen": "https://www.pbteen.com/search/results.html?words={q}",
    "etsy": "https://www.etsy.com/search?q={q}",
    "urban": "https://www.urbanoutfitters.com/search?q={q}",
}
RETAILERS_BY_TIER = {
    "save": ["amazon", "target"],
    "mid": ["amazon", "target", "wayfair"],
    "splurge": ["pbteen", "urban", "amazon"],
}
ZONE_EXTRA = {"Walls": ["etsy"]}
# Hidden or utility items: shop on function and size, not on style words
FUNCTIONAL = {"duvet-insert", "topper", "mattress-protector", "pillows", "bulbs", "rug-pad", "curtain-rod",
              "hooks", "under-bed-bins", "closet", "power", "over-door", "loft-light", "bed-caddy"}


def _when_ok(slot: ProductSlot, bed_state: str) -> bool:
    match slot.when:
        case None:
            return True
        case "lofted":
            return bed_state in ("lofted", "top_bunk")
        case "not_top_bunk":
            return bed_state != "top_bunk"
        case "raised_not_lofted":
            return bed_state == "raised"
        case "under_bed_storage":
            return bed_state in ("raised", "standard")
    return True


def _spec(slot: ProductSlot, fit: dict, occ: str | None) -> str:
    o = fit["occupants"].get(occ or "A", {})
    w = fit["window"]
    match slot.size_rule:
        case "twin_xl_duvet":
            return "Twin XL (68x90in to 68x92in); a Twin XL/Full also works for a fuller drape"
        case "twin_xl_sheets":
            return "Twin XL 39x80in, 12-15in deep pockets so they fit over the topper"
        case "twin_xl_topper":
            return "Twin XL 39x80in"
        case "bed_skirt":
            return f"Twin XL, {o.get('bed_skirt_drop_in', 30)}in drop (bed is raised; hides under-bed storage)"
        case "headboard":
            return "39-41in wide, hangs on the wall with no damage (strips or over-bed hooks); top 20-28in above the mattress"
        case "rug":
            r = fit["rug"]
            return f"{r['size']} ft ({r['inches'][0]}x{r['inches'][1]}in), low pile so the door clears it"
        case "curtains":
            return (f"2 panels, {w['panel_length_in']}in long, each 50-54in wide, covering a {w['rod_span_in']}in rod span. "
                    "Look for a flame-retardant label")
        case "curtain_rod":
            return f"Adjustable to at least {w['rod_span_in']}in; no-drill window-frame brackets or a tension rod"
        case "focal_wall":
            return (f"About {o.get('focal_wall_sqft')} sq ft, so {o.get('wallpaper_rolls')} standard peel-and-stick rolls "
                    "(20.5in x 18ft) with 15% extra")
        case "art_above_bed":
            return o.get("art_recommendation", "")
        case "mirror":
            return "Over-the-door or leaning, 14x50in minimum"
        case "under_bed":
            clr = o.get("under_bed_clearance_in", 12)
            return f"Max {max(int(clr) - 1, 6)}in tall (raise the bed to the top setting for more room), up to 36in deep"
        case "desk_mat":
            dw = o.get("desk_width_in") or 42
            return f"About {int(dw) - 6}x17in to fit a {int(dw)}in desk"
        case "statement_light":
            return "Plug-in only, with an on-cord switch; cord can be hidden with adhesive cord clips"
        case "seating":
            return fit["seating"].capitalize()
        case "decor":
            return "Three to five small objects, grouped in odd numbers"
    return ""


def _style(slot: ProductSlot, a: Aesthetic, v: VariantChoices, occ: str | None) -> str:
    base = next((s.name for s in a.palette if s.role == "base"), a.palette[0].name)
    secondary = next((s.name for s in a.palette if s.role == "secondary"), base)
    if slot.id in FUNCTIONAL:
        return "Functional: choose on fit and quality; keep it neutral or hidden"
    m = {
        "duvet": v.bedding.get(occ or "A", ""),
        "sheets": f"{a.textiles[0]} in {secondary}",
        "headboard": v.headboard,
        "focal-wall": v.focal_wall,
        "rug": v.rug,
        "statement-light": v.lighting,
        "art": v.art,
        "decor": ", ".join(v.decor),
        "accent-pillows": f"{v.accent} accent with {a.patterns[0]}",
        "throw": f"{a.textiles[0]} in {v.accent} or {base}",
        "curtains": f"{a.textiles[0]} in {base}",
        "euro-shams": f"{a.textiles[0]} in {base}",
        "desk-lamp": f"{a.materials[0]} or {a.materials[-1]} finish",
        "seating": f"{a.textiles[0]} or {a.materials[0]}",
        "plants": "trailing pothos, olive tree or eucalyptus stems",
    }
    return m.get(slot.id) or f"{a.name}: {', '.join(a.shopping_keywords[:3])}"


def _query(slot: ProductSlot, style: str, a: Aesthetic) -> str:
    if slot.id in FUNCTIONAL:
        return slot.base_query
    stop = {"with", "and", "the", "a", "an", "in", "of", "or", "as", "at", "to", "on", "from", "using", "hung", "each"}
    words = [w.strip(",.;:()") for w in style.lower().split()]
    words = [w for w in words if w and w not in stop and not w.isdigit()][:5]
    terms = list(dict.fromkeys(slot.base_query.split() + words))
    if len(words) < 2:
        terms += a.shopping_keywords[:2]
    return " ".join(terms)


def _links(q: str, zone: str, tier: str) -> dict[str, str]:
    tag = os.environ.get("AMAZON_ASSOC_TAG", "YOURTAG-20")
    out = {}
    for r in RETAILERS_BY_TIER[tier] + ZONE_EXTRA.get(zone, []):
        out[r] = LINK_TEMPLATES[r].format(q=quote_plus(q), amazon_tag=tag)
    return out


def build_list(layout: Layout, a: Aesthetic, v: VariantChoices, fit: dict, slots: list[ProductSlot],
               tier: str = "mid", include_optional: bool = True) -> tuple[list[ShoppingItem], list[float]]:
    items: list[ShoppingItem] = []
    for slot in slots:
        if not slot.required and not include_optional:
            continue
        targets = occupants(layout) if slot.per == "occupant" else [None]
        for occ in targets:
            state = fit["occupants"][occ]["bed_state"] if occ else ("lofted" if fit["any_lofted"] else "standard")
            if slot.per == "occupant" and not _when_ok(slot, state):
                continue
            if slot.per == "room" and slot.when and not _when_ok(slot, state):
                continue
            style = _style(slot, a, v, occ)
            q = _query(slot, style, a)
            items.append(ShoppingItem(
                slot_id=slot.id, zone=slot.zone, name=slot.name, occupant=occ, qty=slot.qty,
                spec=_spec(slot, fit, occ), style_direction=style, search_query=q,
                price_range=slot.price[tier], links=_links(q, slot.zone, tier), dorm_rules=slot.dorm_rules,
            ))
    lo = sum(i.price_range[0] * i.qty for i in items)
    hi = sum(i.price_range[1] * i.qty for i in items)
    return items, [round(lo), round(hi)]
