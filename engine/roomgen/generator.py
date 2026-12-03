"""Assemble designs and write them to disk.

output/
  catalog.json                      index of every generated design
  bases/<layout>.<arr>.<cam>.png    neutral reference renders (optional)
  designs/<design-id>/
      design.json                   full Design record (choices, fit, prompts, list)
      prompts.md                    prompts ready to paste into any image tool
      floorplan.svg
      shopping_list.csv
      <camera>.png                  renders (when a renderer is used)
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from . import floorplan, loader, prompt_builder, renderers, shopping, variations
from .layout_fit import compute_fit
from .models import Design


def design_id(layout_id: str, arr_id: str, aesthetic_id: str, seed: int) -> str:
    return f"{layout_id}--{arr_id}--{aesthetic_id}--{seed:03d}"


def build(layout_id: str, aesthetic_id: str, seed: int, arrangement_id: str | None = None, tier: str = "mid") -> Design:
    layout = loader.get_layout(layout_id)
    arr = layout.arrangement(arrangement_id)
    a = loader.get_aesthetic(aesthetic_id)
    fit = compute_fit(layout, arr)
    v = variations.choose(layout, arr.id, a, seed)
    prompts = prompt_builder.build_prompts(layout, arr, a, v, fit)
    items, total = shopping.build_list(layout, a, v, fit, loader.product_slots(), tier=tier)
    return Design(
        id=design_id(layout.id, arr.id, a.id, seed),
        name=f"{a.name} · {v.accent} No. {seed:02d}",
        layout_id=layout.id, arrangement_id=arr.id, aesthetic_id=a.id, tier=tier,
        choices=v, fit=fit, prompts=prompts, negative_prompt=prompt_builder.negative_prompt(a),
        shopping_list=items, estimated_total=total,
    )


def write(design: Design, out: Path, renderer: renderers.Renderer | None = None, use_base: bool = False,
          cameras: list[str] | None = None) -> Path:
    layout = loader.get_layout(design.layout_id)
    arr = layout.arrangement(design.arrangement_id)
    a = loader.get_aesthetic(design.aesthetic_id)
    d = out / "designs" / design.id
    d.mkdir(parents=True, exist_ok=True)

    (d / "floorplan.svg").write_text(floorplan.render_svg(layout, arr, a))

    if renderer and renderer.name != "none":
        for cam, prompt in design.prompts.items():
            if cameras and cam not in cameras:
                continue
            ref = out / "bases" / f"{layout.id}.{arr.id}.{cam}.png" if use_base else None
            path = renderer.render(prompt, design.negative_prompt, d / f"{cam}.png", ref)
            if path:
                design.renders[cam] = path.name
    else:  # keep renders produced by an earlier run
        design.renders = {p.stem: p.name for p in d.glob("*.png")}

    (d / "design.json").write_text(design.model_dump_json(indent=2))
    _write_prompts_md(design, d / "prompts.md")
    _write_csv(design, d / "shopping_list.csv")
    _update_catalog(design, out)
    return d


def render_bases(layout_id: str, arrangement_id: str | None, out: Path, renderer: renderers.Renderer,
                 cameras: list[str] | None = None) -> list[Path]:
    layout = loader.get_layout(layout_id)
    arr = layout.arrangement(arrangement_id)
    (out / "bases").mkdir(parents=True, exist_ok=True)
    paths = []
    for cam in prompt_builder.cameras_for(arr, layout):
        if cameras and cam.id not in cameras:
            continue
        p = out / "bases" / f"{layout.id}.{arr.id}.{cam.id}.png"
        prompt = prompt_builder.build_base_prompt(layout, arr, cam)
        (p.with_suffix(".txt")).write_text(prompt)
        if renderer.name != "none":
            renderer.render(prompt, "people, text, decor, clutter", p)
        paths.append(p)
    return paths


def _write_prompts_md(design: Design, path: Path):
    lines = [f"# {design.name}", "", f"`{design.id}`", "",
             f"Negative prompt: `{design.negative_prompt}`", ""]
    for cam, p in design.prompts.items():
        lines += [f"## {cam}", "", p, ""]
    path.write_text("\n".join(lines))


def _write_csv(design: Design, path: Path):
    with path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["zone", "item", "occupant", "qty", "spec", "style_direction", "search_query",
                    "price_low", "price_high", "primary_link", "product_url", "dorm_rules"])
        for i in design.shopping_list:
            w.writerow([i.zone, i.name, i.occupant or "shared", i.qty, i.spec, i.style_direction, i.search_query,
                        i.price_range[0], i.price_range[1], next(iter(i.links.values()), ""), i.product_url or "",
                        " | ".join(i.dorm_rules)])


def _update_catalog(design: Design, out: Path):
    cat_path = out / "catalog.json"
    cat = json.loads(cat_path.read_text()) if cat_path.exists() else {}
    cat[design.id] = {"name": design.name, "layout": design.layout_id, "arrangement": design.arrangement_id,
                      "aesthetic": design.aesthetic_id, "tier": design.tier, "total": design.estimated_total,
                      "renders": design.renders}
    cat_path.write_text(json.dumps(dict(sorted(cat.items())), indent=2))
