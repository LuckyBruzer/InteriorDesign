"""Static HTML lookbook for reviewing generated designs locally (open output/index.html).

Styled after the brand direction (docs/brand/style-direction.md) so the review pages
double as a first draft of the storefront.
"""
from __future__ import annotations

import html
import json
from collections import defaultdict
from pathlib import Path

from . import loader
from .models import Design

CSS = """
:root{--salt:#F7F4EF;--linen:#EFE9E1;--sand:#DCD2C4;--drift:#A39684;--ink:#2E2C29;--sea:#8FA3AD}
*{box-sizing:border-box}body{margin:0;background:var(--salt);color:var(--ink);font:16px/1.65 'Jost',system-ui,sans-serif}
h1,h2,h3{font-family:'Cormorant Garamond',Georgia,serif;font-weight:500;letter-spacing:.01em;margin:.2em 0}
h1{font-size:clamp(2.2rem,5vw,3.6rem)}a{color:inherit}a:hover{color:var(--sea)}
.wrap{max-width:1200px;margin:0 auto;padding:48px 16px}
.eyebrow{text-transform:uppercase;letter-spacing:.18em;font-size:.72rem;color:var(--drift)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:40px 28px;margin-top:40px}
.card img,.card object{width:100%;aspect-ratio:3/2;object-fit:cover;background:var(--linen);display:block}
.card h3{font-size:1.45rem;margin-top:12px}.meta{font-size:.85rem;color:var(--drift)}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin-top:24px}
.filters button{background:none;border:1px solid var(--sand);padding:6px 14px;font:inherit;font-size:.8rem;
 letter-spacing:.12em;text-transform:uppercase;cursor:pointer;color:var(--ink)}
.filters button.on{background:var(--ink);color:var(--salt)}
.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px}
.gallery img{width:100%;display:block}
table{width:100%;border-collapse:collapse;font-size:.9rem}td,th{padding:10px 8px;border-bottom:1px solid var(--sand);
 text-align:left;vertical-align:top}th{font-weight:500;color:var(--drift);text-transform:uppercase;letter-spacing:.1em;font-size:.72rem}
.swatches{display:flex;gap:6px;margin:12px 0}.swatches span{width:28px;height:28px;border-radius:50%;border:1px solid var(--sand)}
details{margin:12px 0}summary{cursor:pointer;color:var(--drift)}pre{white-space:pre-wrap;background:var(--linen);padding:16px;font-size:.82rem}
.plan{max-width:420px}
"""
HEAD = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">'
        '<title>%TITLE%</title><style>' + CSS + '</style></head><body><div class="wrap">')


def _thumb(design_dir: str, renders: dict) -> str:
    if renders:
        first = renders.get("hero") or next(iter(renders.values()))
        return f'<img src="{design_dir}/{first}" alt="" loading="lazy">'
    return f'<img src="{design_dir}/floorplan.svg" alt="floor plan" loading="lazy" style="object-fit:contain">'


def build(out: Path) -> Path:
    cat = json.loads((out / "catalog.json").read_text())
    aes = loader.aesthetics()
    lays = loader.layouts()
    cards = []
    for did, c in cat.items():
        ddir = f"designs/{did}"
        cards.append(
            f'<a class="card" data-a="{c["aesthetic"]}" data-l="{c["layout"]}" href="{ddir}/index.html" style="text-decoration:none">'
            f'{_thumb(ddir, c["renders"])}<div class="eyebrow">{html.escape(lays[c["layout"]].name)}</div>'
            f'<h3>{html.escape(c["name"])}</h3><div class="meta">Shop the look · ${int(c["total"][0] // lays[c["layout"]].occupants)}–${int(c["total"][1] // lays[c["layout"]].occupants)} per person ({c["tier"]})</div></a>')
        _design_page(out / "designs" / did)
    btn = lambda key, val, label: f'<button data-k="{key}" data-v="{val}">{html.escape(label)}</button>'
    filters = ('<div class="filters">' + btn("a", "", "All looks") +
               "".join(btn("a", k, v.name) for k, v in aes.items() if any(c["aesthetic"] == k for c in cat.values())) +
               "</div><div class=\"filters\">" + btn("l", "", "All rooms") +
               "".join(btn("l", k, v.name) for k, v in lays.items() if any(c["layout"] == k for c in cat.values())) + "</div>")
    js = """<script>const f={a:'',l:''};document.querySelectorAll('.filters button').forEach(b=>b.onclick=()=>{
f[b.dataset.k]=b.dataset.v;document.querySelectorAll(`.filters button[data-k=${b.dataset.k}]`).forEach(x=>x.classList.toggle('on',x===b));
document.querySelectorAll('.card').forEach(c=>c.style.display=(!f.a||c.dataset.a===f.a)&&(!f.l||c.dataset.l===f.l)?'':'none')});</script>"""
    page = (HEAD.replace("%TITLE%", "Dorm Design Lookbook") +
            f'<div class="eyebrow">Internal lookbook · {len(cat)} designs</div><h1>Designer dorms, already sized for yours.</h1>'
            f'{filters}<div class="grid">{"".join(cards)}</div></div>{js}</body></html>')
    idx = out / "index.html"
    idx.write_text(page)
    return idx


def _design_page(d: Path):
    design = Design.model_validate_json((d / "design.json").read_text())
    a = loader.get_aesthetic(design.aesthetic_id)
    layout = loader.get_layout(design.layout_id)
    gallery = "".join(f'<img src="{f}" alt="{html.escape(c)}">' for c, f in design.renders.items())
    sw = "".join(f'<span title="{html.escape(s.name)}" style="background:{s.hex}"></span>' for s in a.palette)
    by_zone = defaultdict(list)
    for i in design.shopping_list:
        by_zone[i.zone].append(i)
    rows = ""
    for zone, items in by_zone.items():
        rows += f'<tr><th colspan="4">{zone}</th></tr>'
        for i in items:
            links = " · ".join(f'<a href="{html.escape(u)}" target="_blank" rel="sponsored noopener">{r}</a>' for r, u in i.links.items())
            who = f" ({i.occupant})" if i.occupant and layout.occupants > 1 else ""
            rows += (f"<tr><td><b>{html.escape(i.name)}</b>{who}<br><span class='meta'>{html.escape(i.style_direction)}</span></td>"
                     f"<td>{html.escape(i.spec)}</td><td>${i.price_range[0]:.0f}–${i.price_range[1]:.0f}{' ×' + str(i.qty) if i.qty > 1 else ''}</td><td>{links}</td></tr>")
    prompts = "".join(f"<details><summary>{c} prompt</summary><pre>{html.escape(p)}</pre></details>" for c, p in design.prompts.items())
    page = (HEAD.replace("%TITLE%", html.escape(design.name)) +
            f'<a class="eyebrow" href="../../index.html">← All designs</a>'
            f'<div class="eyebrow" style="margin-top:24px">{html.escape(layout.name)} · {html.escape(design.arrangement_id)} · {design.fit["room_ft"][0]}′ × {design.fit["room_ft"][1]}′</div>'
            f'<h1>{html.escape(design.name)}</h1><p>{html.escape(a.tagline)} {html.escape(a.description)}</p><div class="swatches">{sw}</div>'
            f'<div class="gallery">{gallery}</div>'
            f'<h2 style="margin-top:40px">The plan</h2><object class="plan" data="floorplan.svg" type="image/svg+xml"></object>'
            f'<p class="meta">Fits {html.escape(layout.covers)}. Rug: {design.fit["rug"]["size"]} ft.</p>'
            f'<h2 style="margin-top:40px">Shop the room</h2><p class="meta">Estimated total ${design.estimated_total[0]:.0f}–${design.estimated_total[1]:.0f} ({design.tier} tier). '
            f'We may earn a commission from these links.</p><table>{rows}</table>'
            f'<h2 style="margin-top:40px">Render prompts</h2>{prompts}</div></body></html>')
    (d / "index.html").write_text(page)
