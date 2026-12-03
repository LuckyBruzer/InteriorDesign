"""Turn (layout, arrangement, aesthetic, variant) into image-model prompts.

Prompts have three parts:
1. GEOMETRY: from the layout file, and the same for every aesthetic. Keeping it
   fixed keeps the room believable and lets one base render serve as the
   reference image for every style.
2. STYLING: from the aesthetic and the variant choices.
3. CAMERA: one prompt per camera preset.
"""
from __future__ import annotations

from .models import Aesthetic, Arrangement, Camera, Layout, VariantChoices
from .layout_fit import occupants

SIDE_NAMES = {"A": "the left-side resident", "B": "the right-side resident", "C": "the third resident"}

DEFAULT_CAMERAS = [
    Camera(id="hero", label="Doorway wide",
           description="Wide-angle view from the open entry doorway at standing eye level (5 ft), looking straight down "
                       "the room toward the window, the whole room visible, 16mm lens, vertical lines kept straight."),
    Camera(id="reverse", label="Window looking back",
           description="Wide view from beside the window looking back toward the entry door and wardrobes, 18mm lens, eye level."),
    Camera(id="bed", label="Bed vignette",
           description="Three-quarter close view of the left-side bed: bedding layers, headboard treatment, wall art and "
                       "bedside styling, 35mm lens, shallow depth of field."),
    Camera(id="desk", label="Desk vignette",
           description="Close view of the left-side desk: lamp, organizers, chair cushion and the wall above, 35mm lens."),
]

KEEP_FURNITURE = ("Keep the existing school-provided furniture exactly as described: plain light maple wood-laminate "
                  "twin XL bed frames, desks, chairs, dressers and wardrobes. Do not replace, restyle or add large "
                  "furniture; style the room only with bedding, textiles, rugs, lighting, wall decor and accessories.")


def cameras_for(arr: Arrangement, layout: Layout) -> list[Camera]:
    cams = arr.cameras or DEFAULT_CAMERAS
    if layout.occupants == 1:
        cams = [c.model_copy(update={"description": c.description.replace("left-side ", "")}) for c in cams]
    return cams


def geometry_block(layout: Layout, arr: Arrangement) -> str:
    return f"{arr.description} Finishes: {layout.finishes}. {KEEP_FURNITURE}"


def styling_block(layout: Layout, a: Aesthetic, v: VariantChoices, fit: dict) -> str:
    palette = ", ".join(f"{s.name} ({s.hex})" for s in a.palette)
    occs = occupants(layout)
    if len(occs) == 1:
        bedding = f"Bedding: {v.bedding['A']}."
    else:
        bedding = "Bedding (roommates coordinate, not identical): " + "; ".join(
            f"{SIDE_NAMES[o]}: {v.bedding[o]}" for o in occs) + "."
    rug = fit["rug"]
    lofted_note = (" Lofted beds have clip-on reading lights and hanging bedside caddies; the space under each loft "
                   "is styled as a cozy desk nook." if fit["any_lofted"] else "")
    return (
        f"Interior style: {a.name}. {a.description} "
        f"Color palette: {palette}, with {v.accent} as the featured accent. "
        f"Materials: {', '.join(a.materials)}. Textiles: {', '.join(a.textiles)}. "
        f"{bedding} Headboards: {v.headboard}. "
        f"Wall behind each bed: {v.focal_wall}. "
        f"Floor: a {rug['size']} ft {v.rug} laid {rug['orientation']} in the open floor between the beds. "
        f"Window: curtains hung high and wide from a no-drill rod, floor-skimming panels coordinating with the palette. "
        f"Lighting: {v.lighting}, warm 2700K glow, plus desk lamps.{lofted_note} "
        f"Wall art: {v.art}. Styling accents: {', '.join(v.decor)}."
    )


def build_prompts(layout: Layout, arr: Arrangement, a: Aesthetic, v: VariantChoices, fit: dict) -> dict[str, str]:
    geo = geometry_block(layout, arr)
    sty = styling_block(layout, a, v, fit)
    prompts = {}
    for cam in cameras_for(arr, layout):
        prompts[cam.id] = (
            f"Photorealistic interior photograph of a real college dorm room. {a.photography}. "
            f"ROOM: {geo} STYLE: {sty} CAMERA: {cam.description} "
            "Accurate real-world scale and proportions for a small dorm room, believable and achievable decor, "
            "no people, no text."
        )
    return prompts


def build_base_prompt(layout: Layout, arr: Arrangement, cam: Camera) -> str:
    """Neutral 'white-box' render of the empty, school-furnished room, used as the geometry
    reference/control image when rendering every aesthetic."""
    return (
        "Photorealistic interior photograph of an empty, freshly cleaned college dorm room before move-in, "
        "neutral soft daylight, no decor, bare mattresses. "
        f"ROOM: {geometry_block(layout, arr)} CAMERA: {cam.description} Accurate real-world scale, no people, no text."
    )


def negative_prompt(a: Aesthetic) -> str:
    return ", ".join(dict.fromkeys(a.avoid + ["king bed", "queen bed", "luxury hotel", "huge room", "high ceilings",
                                               "fireplace", "multiple windows"]))
