"""Typed schemas for property layouts, aesthetics, the product catalog and generated designs.

All dimensions are in INCHES. Each room has its own top-down coordinate system:
  x = across the room's width (0 = left wall when standing in the room's entry doorway)
  y = along the room's length (0 = entry/near wall, max = far wall)
"""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

Wall = Literal["near", "far", "left", "right"]
RoomKind = Literal["living", "kitchen", "bedroom", "bath", "outdoor", "loft"]
FurnitureKind = Literal[
    # purchasable
    "sofa", "sleeper_sofa", "sectional", "accent_chair", "coffee_table", "side_table", "media_console", "tv",
    "dining_table", "dining_chair", "dining_bench", "bar_stool", "bed", "bunk_bed", "daybed", "nightstand",
    "dresser", "desk", "desk_chair", "luggage_rack", "bed_bench", "console_table",
    "outdoor_sofa", "outdoor_chair", "outdoor_table", "outdoor_dining_table", "outdoor_dining_chair", "fire_pit",
    # fixed: part of the property, drawn on plans but never bought
    "counter", "island", "vanity", "toilet", "tub", "shower", "fireplace", "hot_tub",
]
FIXED_KINDS = {"counter", "island", "vanity", "toilet", "tub", "shower", "fireplace", "hot_tub"}
BedSize = Literal["twin", "full", "queen", "king", "twin-twin", "twin-full"]


# ---------------------------------------------------------------- layouts
class Opening(BaseModel):
    kind: Literal["door", "window", "slider", "opening"]
    wall: Wall
    offset: float = Field(description="Distance from the wall's start corner to the opening's near edge")
    width: float
    sill: float = 0
    height: float = 80


class Furniture(BaseModel):
    id: str
    kind: FurnitureKind
    x: float
    y: float
    w: float  # size along x
    d: float  # size along y
    h: float = 30
    elevated: float = 0  # underside height off the floor (wall-mounted TV etc.)
    size: Optional[BedSize] = None  # beds / bunks / sleeper sofas
    note: str = ""

    @property
    def fixed(self) -> bool:
        return self.kind in FIXED_KINDS


class Camera(BaseModel):
    id: str
    label: str
    description: str


class Room(BaseModel):
    id: str
    kind: RoomKind
    name: str
    width: float
    length: float
    ceiling: float = 96
    openings: list[Opening] = []
    description: str  # natural-language spatial description used in prompts
    furniture: list[Furniture] = []
    rug_zone: Optional[tuple[float, float, float, float]] = None  # x, y, w, d of the main seating/rug area
    cameras: list[Camera] = []  # empty -> defaults for the room kind


class Arrangement(BaseModel):
    id: str
    name: str
    description: str
    sleeps: int
    rooms: list[Room]

    def room(self, room_id: str) -> Room:
        return next(r for r in self.rooms if r.id == room_id)


class Property(BaseModel):
    id: str
    name: str
    kind: Literal["condo", "house", "cabin"]
    bedrooms: int
    baths: float
    sqft: int
    covers: str  # adaptation range
    markets: str  # where this property type dominates
    finishes: str  # baseline finishes for render realism
    arrangements: list[Arrangement]

    def arrangement(self, arr_id: Optional[str]) -> Arrangement:
        if arr_id is None:
            return self.arrangements[0]
        for a in self.arrangements:
            if a.id == arr_id:
                return a
        raise KeyError(f"{self.id} has no arrangement {arr_id!r}; options: {[a.id for a in self.arrangements]}")


# --------------------------------------------------------------- aesthetics
class Swatch(BaseModel):
    name: str
    hex: str
    role: Literal["base", "secondary", "accent", "metal", "wood", "pop"]


class Aesthetic(BaseModel):
    id: str = Field(description="kebab-case slug, e.g. 'coastal-calm'")
    name: str
    tagline: str
    description: str = Field(description="2-3 sentence art direction")
    guest_appeal: str = Field(description="Which guests and markets this look books best with, and why")
    palette: list[Swatch] = Field(min_length=4, max_length=8)
    materials: list[str]
    textiles: list[str]
    patterns: list[str]
    sofa_options: list[str] = Field(min_length=3, description="sofa looks in durable performance fabrics or leather")
    bed_options: list[str] = Field(min_length=3, description="bed frame + headboard looks")
    bedding_options: list[str] = Field(min_length=3, description="distinct bedding looks to rotate across bedrooms")
    focal_wall_options: list[str] = Field(min_length=3, description="paint, limewash, wallpaper or paneling feature walls")
    rug_options: list[str] = Field(min_length=3)
    lighting_options: list[str] = Field(min_length=3, description="statement fixtures and lamps")
    art_options: list[str] = Field(min_length=3, description="art / gallery wall themes")
    signature_options: list[str] = Field(min_length=3, description="the Instagrammable 'photo moment' that sells the listing")
    outdoor_options: list[str] = Field(min_length=3, description="patio/deck styling")
    accent_decor: list[str]
    photography: str = Field(description="render photography direction")
    avoid: list[str] = Field(description="negative prompt terms")
    shopping_keywords: list[str] = Field(description="style words appended to product searches")


# ----------------------------------------------------------------- catalog
Tier = Literal["save", "mid", "splurge"]


class CatalogItem(BaseModel):
    id: str
    zone: str
    name: str
    base_query: str
    price: dict[str, list[float]]  # tier -> [low, high] USD, per unit
    qty_rule: str = "1"  # "N" | "per_sleeps:N" | "per_window:N" | "per_bed:N" | "per_bath:N" | "per_nightstand:N"
    size_rule: Optional[str] = None
    style_key: Optional[str] = None  # VariantChoices attribute that drives the look; None = functional item
    rules: list[str] = []  # durability / safety / turnover notes
    when: Optional[str] = None  # condition key, see shopping._when_ok


class ShoppingItem(BaseModel):
    item_id: str
    room: str  # room name, or "Whole home"
    zone: str
    name: str
    qty: int
    spec: str
    style_direction: str
    search_query: str
    price_range: list[float]  # per unit
    links: dict[str, str]
    rules: list[str]
    product_url: Optional[str] = None  # filled when a human/agent curates a specific SKU


# ------------------------------------------------------------------- design
class VariantChoices(BaseModel):
    seed: int
    accent: str
    sofa: str
    bed_style: str
    bedding: dict[str, str]  # bedroom id -> bedding look
    focal_wall: str
    rug: str
    lighting: str
    art: str
    signature: str
    outdoor: str
    decor: list[str]


class Design(BaseModel):
    id: str
    name: str
    property_id: str
    arrangement_id: str
    aesthetic_id: str
    tier: Tier
    sleeps: int
    choices: VariantChoices
    fit: dict
    prompts: dict[str, str]  # "room:camera" -> positive prompt
    negative_prompt: str
    shopping_list: list[ShoppingItem]
    estimated_total: list[float]
    renders: dict[str, str] = {}
