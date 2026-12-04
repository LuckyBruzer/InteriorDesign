"""Engine sanity tests: geometry is physically valid, declared sleep counts match the
beds, generation is deterministic, and every property x aesthetic builds."""
import itertools

import pytest

from roomgen import generator, loader
from roomgen.layout_fit import arrangement_sleeps, compute_fit

PROPS = list(loader.properties().values())
ARRS = [(p, a) for p in PROPS for a in p.arrangements]
ROOMS = [(p, a, r) for p, a in ARRS for r in a.rooms]
ids = lambda x: getattr(x, "id", "")


def _overlap(f, g):
    return f.x < g.x + g.w and g.x < f.x + f.w and f.y < g.y + g.d and g.y < f.y + f.d


@pytest.mark.parametrize("prop,arr,room", ROOMS, ids=ids)
def test_furniture_inside_room(prop, arr, room):
    for f in room.furniture:
        assert 0 <= f.x and f.x + f.w <= room.width, f"{room.id}/{f.id} outside x"
        assert 0 <= f.y and f.y + f.d <= room.length, f"{room.id}/{f.id} outside y"
        assert f.elevated + f.h <= room.ceiling, f"{room.id}/{f.id} hits the ceiling"


@pytest.mark.parametrize("prop,arr,room", ROOMS, ids=ids)
def test_floor_furniture_does_not_overlap(prop, arr, room):
    floor = [f for f in room.furniture if f.elevated == 0]
    for f, g in itertools.combinations(floor, 2):
        assert not _overlap(f, g), f"{room.id}: {f.id} overlaps {g.id}"


@pytest.mark.parametrize("prop,arr,room", ROOMS, ids=ids)
def test_openings_on_walls(prop, arr, room):
    for o in room.openings:
        span = room.width if o.wall in ("near", "far") else room.length
        assert 0 <= o.offset and o.offset + o.width <= span, f"{room.id}: opening off the wall"


@pytest.mark.parametrize("prop,arr", ARRS, ids=ids)
def test_declared_sleeps_matches_beds(prop, arr):
    assert arrangement_sleeps(arr) == arr.sleeps


@pytest.mark.parametrize("prop,arr", ARRS, ids=ids)
def test_bedroom_count(prop, arr):
    fit = compute_fit(arr)
    assert sum(1 for r in arr.rooms if r.kind == "bedroom") == prop.bedrooms
    assert fit["baths"] == int(prop.baths)


@pytest.mark.parametrize("prop,arr", ARRS, ids=ids)
def test_rugs_fit_rooms(prop, arr):
    fit = compute_fit(arr)
    for room in arr.rooms:
        rug = fit["rooms"][room.id]["rug"]
        if rug:
            s, l = rug["inches"]
            assert s <= min(room.width, room.length) and l <= max(room.width, room.length), room.id


def test_generation_is_deterministic():
    a = generator.build("two-bed", "coastal-calm", 7)
    b = generator.build("two-bed", "coastal-calm", 7)
    assert a.model_dump() == b.model_dump()
    assert a.choices != generator.build("two-bed", "coastal-calm", 8).choices


@pytest.mark.parametrize("aes", list(loader.aesthetics()))
@pytest.mark.parametrize("prop,arr", ARRS, ids=ids)
def test_full_matrix_builds(prop, arr, aes):
    d = generator.build(prop.id, aes, 1, arr.id)
    assert any(k.startswith(next(r.id for r in arr.rooms if r.kind == "living")) for k in d.prompts)
    ids_ = {i.item_id for i in d.shopping_list}
    assert {"mattress", "sheets", "smoke-co", "bath-towels", "cookware"} <= ids_
    n_mattresses = sum(len(r["mattresses"]) for r in d.fit["rooms"].values())
    assert sum(i.qty for i in d.shopping_list if i.item_id == "mattress") == n_mattresses
    towels = next(i for i in d.shopping_list if i.item_id == "bath-towels")
    assert towels.qty == 2 * arr.sleeps
    assert 0 < d.estimated_total[0] < d.estimated_total[1]
    assert all(i.qty > 0 for i in d.shopping_list)
