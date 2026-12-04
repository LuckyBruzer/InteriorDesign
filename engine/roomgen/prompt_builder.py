"""Turn (property, arrangement, aesthetic, variant) into one image prompt per listing shot.

Each prompt has three parts:
1. GEOMETRY: the room description and finishes from the property file. It's the same
   for every aesthetic, so one neutral base render per room can serve as the
   reference image for every style.
2. STYLING: from the aesthetic and the variant choices, using only the pieces that
   are actually in this room.
3. CAMERA: a listing-photo shot list for each room type.
"""
from __future__ import annotations

from .models import Aesthetic, Arrangement, Camera, Property, Room, VariantChoices

CAMS = {
    "living": [
        Camera(id="wide", label="Living: hero",
               description="Wide-angle real-estate listing photo from the entry corner at chest height (4.5 ft), showing the whole "
                           "seating group and the windows, 16mm lens, vertical lines kept straight."),
        Camera(id="detail", label="Living: vignette",
               description="Close styled vignette of the sofa, layered pillows, coffee table styling and the signature feature, 35mm lens."),
    ],
    "kitchen": [Camera(id="wide", label="Kitchen & dining",
                       description="Wide listing photo of the kitchen and dining area from the opposite corner, 18mm lens, eye level, straight verticals.")],
    "bedroom": [
        Camera(id="wide", label="Bedroom: wide", description="Wide listing photo from the doorway showing the whole bedroom, 18mm lens, chest height."),
        Camera(id="bed", label="Bedroom: bed wall", description="Straight-on symmetrical view of the bed and headboard wall, 24mm lens."),
    ],
    "loft": [Camera(id="wide", label="Loft", description="Wide view of the sleeping loft from the top of the stairs, 16mm lens.")],
    "bath": [Camera(id="vignette", label="Bath vignette",
                    description="Styled vignette of the vanity with rolled white towels, refillable dispensers and a small plant, 35mm lens.")],
    "outdoor": [Camera(id="wide", label="Outdoor",
                       description="Wide golden-hour view of the outdoor space from the doorway, string lights glowing softly, 18mm lens.")],
}

HERO = "living:wide"


def cameras_for(room: Room) -> list[Camera]:
    return room.cameras or CAMS[room.kind]


def _first_bedroom(arr: Arrangement) -> str | None:
    return next((r.id for r in arr.rooms if r.kind == "bedroom"), None)


def styling_block(room: Room, arr: Arrangement, a: Aesthetic, v: VariantChoices) -> str:
    kinds = {f.kind for f in room.furniture}
    palette = ", ".join(f"{s.name} ({s.hex})" for s in a.palette)
    parts = [f"Interior style: {a.name}. {a.description}",
             f"Color palette: {palette}, with {v.accent} as the featured accent.",
             f"Materials: {', '.join(a.materials)}. Textiles: {', '.join(a.textiles)}."]
    if kinds & {"sofa", "sleeper_sofa"}:
        sofa = next(f for f in room.furniture if f.kind in ("sofa", "sleeper_sofa"))
        parts.append(f"Sofa: a {round(max(sofa.w, sofa.d))}-inch {v.sofa}, layered with pillows in {v.accent} and {a.patterns[0]}.")
    if "accent_chair" in kinds:
        parts.append(f"Accent chairs in {a.textiles[0]} with {a.materials[0]} details.")
    if "coffee_table" in kinds:
        parts.append(f"Coffee table in {a.materials[1]}, styled with {', '.join(v.decor[:2])}.")
    if room.kind == "living":
        parts.append(f"Signature feature: {v.signature}. Lighting: {v.lighting}, warm 2700K. Wall art: {v.art}.")
    if room.kind == "kitchen":
        parts.append(f"Dining table and chairs in {a.materials[0]} and {a.materials[-1]}, with a statement pendant inspired by: "
                     f"{v.lighting}. Counters styled simply with {v.decor[0]} and a bowl of fruit.")
    if room.kind in ("bedroom", "loft"):
        beds = [f for f in room.furniture if f.kind in ("bed", "daybed")]
        if beds:
            parts.append(f"Beds: {' and '.join(sorted({b.size for b in beds}))} size, {v.bed_style}.")
        if "bunk_bed" in kinds:
            parts.append(f"Bunk beds in {a.materials[0]} with a reading light and shelf for every bunk.")
        parts.append(f"Bedding: {v.bedding.get(room.id, a.bedding_options[0])}, crisp white sheets, hotel-style layered pillows.")
        if room.id == _first_bedroom(arr):
            parts.append(f"Headboard wall: {v.focal_wall}.")
        parts.append(f"Bedside lamps with {a.textiles[0]} shades; floor-length blackout curtains hung high; art above the bed: {v.art}.")
    if room.kind == "outdoor":
        parts.append(f"Outdoor styling: {v.outdoor}, outdoor rug, planters and café string lights.")
    if room.kind == "bath":
        parts.append(f"Crisp white hotel towels, a {a.textiles[0]} bath mat, {a.materials[0]} accents and a small plant.")
    if room.kind in ("living", "bedroom", "loft", "outdoor"):
        parts.append(f"Rug: {v.rug}.")
    return " ".join(parts)


def build_prompts(prop: Property, arr: Arrangement, a: Aesthetic, v: VariantChoices) -> dict[str, str]:
    prompts = {}
    for room in arr.rooms:
        sty = styling_block(room, arr, a, v)
        for cam in cameras_for(room):
            prompts[f"{room.id}:{cam.id}"] = (
                f"Photorealistic interior photograph of the {room.name.lower()} in a professionally designed "
                f"{prop.name.lower()} vacation rental. {a.photography}. "
                f"ROOM: {room.description} Finishes: {prop.finishes}. "
                f"STYLE: {sty} CAMERA: {cam.description} "
                "Accurate real-world scale and proportions, believable and achievable furnishings, no people, no text."
            )
    return prompts


def build_base_prompt(prop: Property, room: Room, cam: Camera) -> str:
    """Neutral render of the room with simple placeholder furniture in the exact positions.
    It's the geometry reference/control image for every aesthetic."""
    return ("Photorealistic interior photograph of a newly built, neutrally furnished room before styling: plain light-gray "
            "placeholder furniture in the exact positions described, no decor, no art, soft daylight. "
            f"ROOM: {room.description} Finishes: {prop.finishes}. CAMERA: {cam.description} "
            "Accurate real-world scale, no people, no text.")


def negative_prompt(a: Aesthetic) -> str:
    return ", ".join(dict.fromkeys(a.avoid + ["mansion", "huge room", "luxury hotel lobby", "unrealistic scale",
                                               "floating furniture", "duplicate furniture"]))
