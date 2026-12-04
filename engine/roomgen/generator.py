"""Assemble designs and write them to disk.

output/
  catalog.json                          index of every generated design
  bases/<property>.<arr>.<room>.<cam>.png   neutral reference renders (optional)
  designs/<design-id>/
      design.json                       full Design record (choices, fit, prompts, list)
      prompts.md                        listing shot list: prompts ready to paste into any image tool
      floorplan.svg                     room-by-room furniture plan
      shopping_list.csv                 sorted by room and zone
      <room>__<camera>.png              renders (when a renderer is used)
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from . import floorplan, loader, prompt_builder, renderers, shopping, variations
from .layout_fit import compute_fit
from .models import Design


def design_id(prop_id: str, arr_id: str, aesthetic_id: str, seed: int) -> str:
    return f"{prop_id}--{arr_id}--{aesthetic_id}--{seed:03d}"


def build(prop_id: str, aesthetic_id: str, seed: int, arrangement_id: str | None = None, tier: str = "mid") -> Design:
    prop = loader.get_property(prop_id)
    arr = prop.arrangement(arrangement_id)
    a = loader.get_aesthetic(aesthetic_id)
    fit = compute_fit(arr)
    v = variations.choose(prop, arr, a, seed)
    items, total = shopping.build_list(arr, a, v, fit, loader.catalog(), tier=tier)
    return Design(
        id=design_id(prop.id, arr.id, a.id, seed),
        name=f"{a.name} · {v.accent} No. {seed:02d}",
        property_id=prop.id, arrangement_id=arr.id, aesthetic_id=a.id, tier=tier, sleeps=fit["sleeps"],
        choices=v, fit=fit, prompts=prompt_builder.build_prompts(prop, arr, a, v),
        negative_prompt=prompt_builder.negative_prompt(a), shopping_list=items, estimated_total=total,
    )


def _file(shot: str) -> str:
    return shot.replace(":", "__") + ".png"


def write(design: Design, out: Path, renderer: renderers.Renderer | None = None, use_base: bool = False,
          shots: list[str] | None = None) -> Path:
    """shots: limit renders to these shot keys ("living:wide") or room ids ("living")."""
    prop = loader.get_property(design.property_id)
    arr = prop.arrangement(design.arrangement_id)
    a = loader.get_aesthetic(design.aesthetic_id)
    d = out / "designs" / design.id
    d.mkdir(parents=True, exist_ok=True)
    (d / "floorplan.svg").write_text(floorplan.render_svg(prop, arr, a))

    if renderer and renderer.name != "none":
        for shot, prompt in design.prompts.items():
            if shots and shot not in shots and shot.split(":")[0] not in shots:
                continue
            ref = out / "bases" / f"{prop.id}.{arr.id}.{shot.replace(':', '.')}.png" if use_base else None
            path = renderer.render(prompt, design.negative_prompt, d / _file(shot), ref)
            if path:
                design.renders[shot] = path.name
    # keep renders from earlier runs
    for p in d.glob("*__*.png"):
        design.renders.setdefault(p.stem.replace("__", ":"), p.name)

    (d / "design.json").write_text(design.model_dump_json(indent=2))
    _write_prompts_md(design, d / "prompts.md")
    _write_csv(design, d / "shopping_list.csv")
    _update_catalog(design, out)
    return d


def render_bases(prop_id: str, arrangement_id: str | None, out: Path, renderer: renderers.Renderer,
                 shots: list[str] | None = None) -> list[Path]:
    prop = loader.get_property(prop_id)
    arr = prop.arrangement(arrangement_id)
    (out / "bases").mkdir(parents=True, exist_ok=True)
    paths = []
    for room in arr.rooms:
        for cam in prompt_builder.cameras_for(room):
            shot = f"{room.id}:{cam.id}"
            if shots and shot not in shots and room.id not in shots:
                continue
            p = out / "bases" / f"{prop.id}.{arr.id}.{room.id}.{cam.id}.png"
            prompt = prompt_builder.build_base_prompt(prop, room, cam)
            p.with_suffix(".txt").write_text(prompt)
            if renderer.name != "none":
                renderer.render(prompt, "people, text, decor, clutter", p)
            paths.append(p)
    return paths


def _write_prompts_md(design: Design, path: Path):
    lines = [f"# {design.name}", "", f"`{design.id}` · sleeps {design.sleeps}", "",
             f"Negative prompt: `{design.negative_prompt}`", "",
             f"Hero listing shot: `{prompt_builder.HERO}`", ""]
    for shot, p in design.prompts.items():
        lines += [f"## {shot}", "", p, ""]
    path.write_text("\n".join(lines))


def _write_csv(design: Design, path: Path):
    with path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["room", "zone", "item", "qty", "spec", "style_direction", "search_query",
                    "unit_price_low", "unit_price_high", "primary_link", "product_url", "notes"])
        for i in design.shopping_list:
            w.writerow([i.room, i.zone, i.name, i.qty, i.spec, i.style_direction, i.search_query,
                        i.price_range[0], i.price_range[1], next(iter(i.links.values()), ""), i.product_url or "",
                        " | ".join(i.rules)])


def _update_catalog(design: Design, out: Path):
    cat_path = out / "catalog.json"
    cat = json.loads(cat_path.read_text()) if cat_path.exists() else {}
    cat[design.id] = {"name": design.name, "property": design.property_id, "arrangement": design.arrangement_id,
                      "aesthetic": design.aesthetic_id, "tier": design.tier, "sleeps": design.sleeps,
                      "total": design.estimated_total, "renders": design.renders}
    cat_path.write_text(json.dumps(dict(sorted(cat.items())), indent=2))
