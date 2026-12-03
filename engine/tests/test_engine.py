"""Engine sanity tests: geometry is physically valid, generation is deterministic,
and every layout x aesthetic combination produces a complete design."""
import itertools

import pytest

from roomgen import generator, loader
from roomgen.layout_fit import LOFT_MIN, compute_fit

LAYOUTS = list(loader.layouts().values())
ARRS = [(l, a) for l in LAYOUTS for a in l.arrangements]


def _overlap(f, g):
    return f.x < g.x + g.w and g.x < f.x + f.w and f.y < g.y + g.d and g.y < f.y + f.d


@pytest.mark.parametrize("layout,arr", ARRS, ids=lambda x: getattr(x, "id", ""))
def test_furniture_inside_room(layout, arr):
    for f in arr.furniture:
        assert 0 <= f.x and f.x + f.w <= layout.width, f.id
        assert 0 <= f.y and f.y + f.d <= layout.length, f.id
        assert f.elevated + f.h <= layout.ceiling, f"{f.id} hits the ceiling"


@pytest.mark.parametrize("layout,arr", ARRS, ids=lambda x: getattr(x, "id", ""))
def test_floor_furniture_does_not_overlap(layout, arr):
    floor = [f for f in arr.furniture if f.elevated == 0]
    for f, g in itertools.combinations(floor, 2):
        assert not _overlap(f, g), f"{f.id} overlaps {g.id}"
    # Things tucked under a raised or lofted bed must fit below it
    for bed in (f for f in arr.furniture if f.kind == "bed" and f.elevated > 0):
        for g in floor:
            if _overlap(bed, g) and g.kind != "bed":
                assert g.h <= bed.elevated, f"{g.id} too tall to sit under {bed.id}"


@pytest.mark.parametrize("layout,arr", ARRS, ids=lambda x: getattr(x, "id", ""))
def test_every_occupant_has_bed_and_desk(layout, arr):
    for occ in ["A", "B", "C"][: layout.occupants]:
        kinds = {f.kind for f in arr.furniture if f.occupant == occ}
        assert {"bed", "desk", "dresser", "wardrobe"} <= kinds, (occ, kinds)


@pytest.mark.parametrize("layout,arr", ARRS, ids=lambda x: getattr(x, "id", ""))
def test_rug_fits_room(layout, arr):
    fit = compute_fit(layout, arr)
    rw, rd = fit["rug"]["inches"]
    assert min(rw, rd) < layout.width and max(rw, rd) < layout.length


def test_generation_is_deterministic():
    a = generator.build("std-double", "coastal-calm", 7)
    b = generator.build("std-double", "coastal-calm", 7)
    assert a.model_dump() == b.model_dump()
    c = generator.build("std-double", "coastal-calm", 8)
    assert a.choices != c.choices


@pytest.mark.parametrize("aes", list(loader.aesthetics()))
@pytest.mark.parametrize("layout,arr", ARRS, ids=lambda x: getattr(x, "id", ""))
def test_full_matrix_builds(layout, arr, aes):
    d = generator.build(layout.id, aes, 1, arr.id)
    assert set(d.prompts) >= {"hero", "bed"}
    assert all("twin XL" in p for p in d.prompts.values())
    slots = {i.slot_id for i in d.shopping_list}
    assert {"duvet", "sheets", "rug", "curtains", "desk-lamp"} <= slots
    lofted = any(f.elevated >= LOFT_MIN for f in arr.furniture if f.kind == "bed")
    assert ("loft-light" in slots) == lofted
    assert d.estimated_total[0] < d.estimated_total[1]
