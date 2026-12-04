"""Deterministic variant generation.

A design is fully determined by (property, arrangement, aesthetic, seed), so the same
inputs always reproduce the same design, and the catalog can be regenerated or
re-rendered at any time.
"""
from __future__ import annotations

import random

from .models import Aesthetic, Arrangement, Property, VariantChoices

OPTION_FIELDS = ("sofa_options", "bed_options", "focal_wall_options", "rug_options", "lighting_options",
                 "art_options", "signature_options", "outdoor_options")


def choose(prop: Property, arr: Arrangement, aesthetic: Aesthetic, seed: int) -> VariantChoices:
    rng = random.Random(f"{prop.id}|{arr.id}|{aesthetic.id}|{seed}")
    accents = [s for s in aesthetic.palette if s.role in ("accent", "pop")] or aesthetic.palette
    bedrooms = [r.id for r in arr.rooms if r.kind in ("bedroom", "loft")]
    # Each bedroom gets a distinct but coordinated bedding look
    start = rng.randrange(len(aesthetic.bedding_options))
    bedding = {rid: aesthetic.bedding_options[(start + i) % len(aesthetic.bedding_options)] for i, rid in enumerate(bedrooms)}
    pick = lambda field: rng.choice(getattr(aesthetic, field))
    return VariantChoices(
        seed=seed,
        accent=rng.choice(accents).name,
        sofa=pick("sofa_options"),
        bed_style=pick("bed_options"),
        bedding=bedding,
        focal_wall=pick("focal_wall_options"),
        rug=pick("rug_options"),
        lighting=pick("lighting_options"),
        art=pick("art_options"),
        signature=pick("signature_options"),
        outdoor=pick("outdoor_options"),
        decor=rng.sample(aesthetic.accent_decor, k=min(3, len(aesthetic.accent_decor))),
    )


def max_unique_variants(aesthetic: Aesthetic) -> int:
    """Count of distinct option combinations for one property arrangement."""
    n = len(aesthetic.bedding_options)
    for f in OPTION_FIELDS:
        n *= len(getattr(aesthetic, f))
    return n
