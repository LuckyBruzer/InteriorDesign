"""Load property layouts, aesthetics and the product catalog from the data/ directory."""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .models import Aesthetic, CatalogItem, Property

DATA = Path(__file__).parent / "data"


@dataclass(frozen=True)
class Catalog:
    furniture: dict[str, CatalogItem]
    bed_kit: list[CatalogItem]
    room_kits: dict[str, list[CatalogItem]]
    property_kit: list[CatalogItem]


def _load_dir(sub: str, model):
    items = {}
    for f in sorted((DATA / sub).glob("*.json")):
        obj = model.model_validate_json(f.read_text())
        items[obj.id] = obj
    return items


@lru_cache
def properties() -> dict[str, Property]:
    return _load_dir("properties", Property)


@lru_cache
def aesthetics() -> dict[str, Aesthetic]:
    return _load_dir("aesthetics", Aesthetic)


@lru_cache
def catalog() -> Catalog:
    raw = json.loads((DATA / "catalog.json").read_text())
    v = CatalogItem.model_validate
    return Catalog(
        furniture={k: v(i) for k, i in raw["furniture"].items()},
        bed_kit=[v(i) for i in raw["bed_kit"]],
        room_kits={k: [v(i) for i in items] for k, items in raw["room_kits"].items()},
        property_kit=[v(i) for i in raw["property_kit"]],
    )


def get_property(prop_id: str) -> Property:
    try:
        return properties()[prop_id]
    except KeyError:
        raise SystemExit(f"Unknown property {prop_id!r}. Options: {', '.join(properties())}")


def get_aesthetic(aesthetic_id: str) -> Aesthetic:
    try:
        return aesthetics()[aesthetic_id]
    except KeyError:
        raise SystemExit(f"Unknown aesthetic {aesthetic_id!r}. Options: {', '.join(aesthetics())}")


def save_aesthetic(a: Aesthetic, overwrite: bool = False) -> Path:
    path = DATA / "aesthetics" / f"{a.id}.json"
    if path.exists() and not overwrite:
        raise SystemExit(f"{path} exists; pass --overwrite to replace it")
    path.write_text(a.model_dump_json(indent=2))
    aesthetics.cache_clear()
    return path
