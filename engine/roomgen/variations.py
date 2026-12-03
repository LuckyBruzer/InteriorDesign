"""Deterministic variant generation.

A design is fully determined by (layout, arrangement, aesthetic, seed), so the same
inputs always reproduce the same design, and the catalog can be regenerated or
re-rendered at any time.
"""
from __future__ import annotations

import random

from .models import Aesthetic, Layout, VariantChoices
from .layout_fit import occupants


def choose(layout: Layout, arrangement_id: str, aesthetic: Aesthetic, seed: int) -> VariantChoices:
    rng = random.Random(f"{layout.id}|{arrangement_id}|{aesthetic.id}|{seed}")
    accents = [s for s in aesthetic.palette if s.role in ("accent", "pop")] or aesthetic.palette
    occs = occupants(layout)
    # Roommates coordinate but don't match: consecutive, distinct bedding options
    start = rng.randrange(len(aesthetic.bedding_options))
    bedding = {o: aesthetic.bedding_options[(start + i) % len(aesthetic.bedding_options)] for i, o in enumerate(occs)}
    return VariantChoices(
        seed=seed,
        accent=rng.choice(accents).name,
        bedding=bedding,
        headboard=rng.choice(aesthetic.headboard_options),
        focal_wall=rng.choice(aesthetic.focal_wall_options),
        rug=rng.choice(aesthetic.rug_options),
        lighting=rng.choice(aesthetic.lighting_options),
        art=rng.choice(aesthetic.art_options),
        decor=rng.sample(aesthetic.accent_decor, k=min(3, len(aesthetic.accent_decor))),
    )


def max_unique_variants(aesthetic: Aesthetic) -> int:
    """Rough count of distinct combinations available for one layout/arrangement."""
    n = 1
    for opts in (aesthetic.bedding_options, aesthetic.headboard_options, aesthetic.focal_wall_options,
                 aesthetic.rug_options, aesthetic.lighting_options, aesthetic.art_options):
        n *= len(opts)
    return n
