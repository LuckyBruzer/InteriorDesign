"""Load layouts, aesthetics and product slots from the data/ directory."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .models import Aesthetic, Layout, ProductSlot

DATA = Path(__file__).parent / "data"


def _load_dir(sub: str, model):
    items = {}
    for f in sorted((DATA / sub).glob("*.json")):
        obj = model.model_validate_json(f.read_text())
        items[obj.id] = obj
    return items


@lru_cache
def layouts() -> dict[str, Layout]:
    return _load_dir("layouts", Layout)


@lru_cache
def aesthetics() -> dict[str, Aesthetic]:
    return _load_dir("aesthetics", Aesthetic)


@lru_cache
def product_slots() -> list[ProductSlot]:
    return [ProductSlot.model_validate(s) for s in json.loads((DATA / "product_slots.json").read_text())]


def get_layout(layout_id: str) -> Layout:
    try:
        return layouts()[layout_id]
    except KeyError:
        raise SystemExit(f"Unknown layout {layout_id!r}. Options: {', '.join(layouts())}")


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
