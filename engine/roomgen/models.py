"""Typed schemas for layouts, aesthetics, product slots and generated designs.

All dimensions are in INCHES. Room coordinate system (top-down plan):
  x = across the room's width (0 = left wall when standing in the doorway)
  y = along the room's length (0 = door wall, max = window wall)
"""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

Wall = Literal["door", "window", "left", "right"]


# ---------------------------------------------------------------- layouts
class Opening(BaseModel):
    kind: Literal["door", "window", "bath_door", "closet"]
    wall: Wall
    offset: float = Field(description="Distance from the wall's start corner to the opening's near edge")
    width: float
    sill: float = 0  # windows only
    height: float = 80


class Furniture(BaseModel):
    id: str
    kind: Literal["bed", "desk", "chair", "dresser", "wardrobe", "nightstand", "shelf"]
    occupant: Optional[str] = None  # "A", "B", "C" or None for shared
    x: float
    y: float
    w: float  # size along x
    d: float  # size along y
    h: float = 30
    elevated: float = 0  # height of the underside off the floor (lofted bed etc.)
    note: str = ""


class Camera(BaseModel):
    id: str
    label: str
    description: str  # natural-language framing used in prompts


class Arrangement(BaseModel):
    id: str
    name: str
    description: str  # natural-language spatial description used in prompts
    furniture: list[Furniture]
    open_floor: tuple[float, float, float, float]  # x, y, w, d: main walkable area for the rug
    cameras: list[Camera] = []  # empty -> default camera set in prompt_builder


class Layout(BaseModel):
    id: str
    name: str
    occupants: int
    width: float
    length: float
    ceiling: float = 96
    covers: str  # human-readable adaptation range
    openings: list[Opening]
    finishes: str  # baseline institutional finishes for render realism
    arrangements: list[Arrangement]

    def arrangement(self, arr_id: Optional[str]) -> Arrangement:
        if arr_id is None:
            return self.arrangements[0]
        for a in self.arrangements:
            if a.id == arr_id:
                return a
        raise KeyError(f"{self.id} has no arrangement {arr_id!r}; options: {[a.id for a in self.arrangements]}")

    def window(self) -> Optional[Opening]:
        return next((o for o in self.openings if o.kind == "window"), None)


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
    palette: list[Swatch] = Field(min_length=4, max_length=8)
    materials: list[str]
    textiles: list[str]
    patterns: list[str]
    bedding_options: list[str] = Field(min_length=3, description="distinct bedding looks to rotate across variants")
    headboard_options: list[str] = Field(min_length=3, description="renter/dorm-safe headboard treatments")
    focal_wall_options: list[str] = Field(min_length=3, description="removable wall treatments behind beds")
    rug_options: list[str] = Field(min_length=3)
    lighting_options: list[str] = Field(min_length=3, description="plug-in/clip-on statement lighting")
    art_options: list[str] = Field(min_length=3, description="art / gallery wall themes")
    accent_decor: list[str]
    photography: str = Field(description="render photography direction")
    avoid: list[str] = Field(description="negative prompt terms")
    shopping_keywords: list[str] = Field(description="style words to append to product searches, e.g. 'linen', 'rattan'")


# ----------------------------------------------------------------- products
class ProductSlot(BaseModel):
    id: str
    zone: Literal["Bed", "Desk", "Walls", "Floor", "Light", "Storage", "Window", "Comfort"]
    name: str
    per: Literal["occupant", "room"]
    base_query: str
    size_rule: Optional[str] = None  # key into layout_fit sizing functions
    qty: int = 1
    price: dict[str, list[float]]  # tier -> [low, high] USD
    dorm_rules: list[str] = []
    required: bool = True
    when: Optional[str] = None  # condition key, e.g. "lofted", "not_lofted"


class ShoppingItem(BaseModel):
    slot_id: str
    zone: str
    name: str
    occupant: Optional[str]
    qty: int
    spec: str
    style_direction: str
    search_query: str
    price_range: list[float]
    links: dict[str, str]
    dorm_rules: list[str]
    product_url: Optional[str] = None  # filled when a human/agent curates a specific SKU


# ------------------------------------------------------------------- design
class VariantChoices(BaseModel):
    seed: int
    accent: str
    bedding: dict[str, str]  # occupant -> bedding look (roommates coordinate, not match)
    headboard: str
    focal_wall: str
    rug: str
    lighting: str
    art: str
    decor: list[str]


class Design(BaseModel):
    id: str
    name: str
    layout_id: str
    arrangement_id: str
    aesthetic_id: str
    tier: Literal["save", "mid", "splurge"]
    choices: VariantChoices
    fit: dict
    prompts: dict[str, str]  # camera id -> positive prompt
    negative_prompt: str
    shopping_list: list[ShoppingItem]
    estimated_total: list[float]
    renders: dict[str, str] = {}
