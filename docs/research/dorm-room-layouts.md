# Dorm Room Layouts: what most rooms have in common

Goal: find the 3–5 room shapes and sizes that most US residence-hall rooms fall into,
so each AI design is built on a room that most students can actually copy.

Status: first pass from published university housing pages (December 2026). Sizes
are rounded to whole feet. Schools describe their own numbers as approximate.

## 1. Sizes schools publish

### Standard doubles (the most common room type)
| School / Hall | Size | Sq ft |
|---|---|---|
| Santa Clara: Sanfilippo | 12' × 18' | 216 |
| Santa Clara: Dunne | 12' × 20' | 240 |
| Santa Clara: Swig (compact) | 12' × 15' | 180 |
| Edgewood College (average double) | 12' × 22'6" | 270 |
| Mississippi State: standard double | 13' × 22' | 286 |
| Western New England | 12' × 22'5" | 269 |
| Messiah: Naugle standard double | 11'6" × 17'6" | 201 |
| Richmond: South Court suite bedroom | 11'1" × 17'5" | 193 |
| Fordham: McKeon double | about 210 sq ft | 210 |

**Most doubles are 11'6"–13' wide and 17'–22' long.** The middle of that range is
about **12' × 19' (≈228 sq ft)**. The width hardly changes from school to school;
the length is what varies. That matters for design: the side-by-side arrangement
works in all of them, and longer rooms just have more floor in the middle.

### Singles
| School / Hall | Size |
|---|---|
| Baylor: Allen/Dawson | 12' × 11' |
| Baylor: Memorial | 12' × 10' |
| Rhodes: Robinson | 11'4"–11'6" × 13'3"–13'4" |
| Colorado School of Mines: Elm | 11'8" × 11'8" |
| Minnesota State Mankato | 10'8" × 15'7" |

Middle of the range: **11' × 13' (≈143 sq ft)**.

### Triples
| School / Hall | Size |
|---|---|
| Richmond: South Court | 17'5" × 22' |
| Messiah: Naugle designed triple | 16'3" × 15'8" |
| Oregon State Cascades | 12' × 24' (private bath) |
| Santa Clara: Dunne extended triple | larger than the 12' × 20' double |

Middle of the range: **16' × 18' (≈288 sq ft)**.

### Suite-style double bedrooms
Messiah 11'6" × 17'6", Richmond 11'1" × 17'5", Oregon State Cascades 12' × 24'
(bathroom shared by four). Middle of the range: **11'6" × 17'** plus a bathroom door
on one of the long walls.

## 2. Furniture schools provide (very consistent)

| Item | Typical size | Notes |
|---|---|---|
| Twin XL mattress | 36" × 80" | Almost every school |
| Bed frame | 38" × 82–86" | Height adjusts. Underneath clearance is usually 28–32" at the top setting |
| Desk | 42–48" W × 24" D × 30–32" H | |
| Dresser, 3 drawers | 29–30" W × 24" D × 30" H | Usually fits under a raised bed |
| Dresser, 5 drawers | about 30" W × 24" D × 45" H | |
| Wardrobe | 34–42" W × 18–24" D × 56–72" H | Some halls have built-in closets instead |
| Ceiling | about 8' | Higher in older buildings |

Typical finishes, to make renders believable: painted cinderblock or plaster
walls (white or off-white), vinyl tile or vinyl plank floors, wood-laminate
furniture provided by the school, one window, often with blinds and a heater
under it.

**What this means for design: we keep the school's furniture and decorate around
it.** Every design uses the provided Twin XL bed, desk, dresser and wardrobe, so
packages never tell anyone to buy furniture they can't bring in.

## 3. The 5 standard layouts (what the engine uses)

| ID | Name | Size | Arrangements | Rooms it covers |
|---|---|---|---|---|
| `std-double` | Classic Double | 12' × 19', 8' ceiling | mirrored, lofted-mirrored | doubles 11'6"–13' × 17'–23' |
| `compact-double` | Compact Double | 11' × 15' | bunked, lofted-both | short doubles under ~16' long (for example Swig) |
| `suite-double` | Suite Double | 11'6" × 17', bathroom door on a long wall | L-corner, mirrored-offset | suite bedrooms, rooms with doors on two walls |
| `std-single` | Classic Single | 11' × 13' | wall-bed, lofted | singles 10'–12' × 11'–16' |
| `std-triple` | Classic Triple | 16' × 18' | bunk + single, three lofted | triples 15'–18' × 15'–22' |

Rule for adapting: a design fits a student's room if the **width is within ±1'**
and the **length is within −2'/+4'** of the standard. Extra length goes into the open
floor in the middle, so the rug or seating grows and nothing else moves. Everything
in the layout files is in inches, so later we can resize a design to a specific
school's exact measurements.

## 4. Gaps to fill next
- Collect 30 or more schools (top 50 by first-year enrollment) into
  `engine/roomgen/data/research/room_samples.csv` and recompute the middle values.
- Find out where the door and window usually sit. We currently assume the door is
  on one short wall and the window is centered on the other.
- Measure window widths (we assume 48") and how often there's a heater under the
  window (that limits curtain length).
- Look into L-shaped and corner rooms as a possible sixth layout.

## Sources
- [Santa Clara: Sanfilippo layout](https://www.scu.edu/living/residential-living-options/video-tours--room-layouts/residence-hall-room-layouts/sanfilippo-room-layout/)
- [Santa Clara: Dunne layouts](https://www.scu.edu/living/residential-living-options/video-tours--room-layouts/residence-hall-room-layouts/dunne-hall-room-layouts)
- [Santa Clara: Swig layouts](https://scu.edu/living/residential-living-options/video-tours--room-layouts/residence-hall-room-layouts/swig-hall-room-layouts)
- [Edgewood College: Dominican Hall](https://edgewood.edu/student-life/housing/dominican)
- [Mississippi State: standard double PDF](https://www.housing.msstate.edu/sites/www.housing.msstate.edu/files/2022-10/Griffis%20%2B%20Hurst%20%2B%20Nunnelee%20%28formerly%20North%29%20Standard%20Double_1_2.pdf)
- [Western New England: room dimensions](https://wne.edu/residence-life/housing/doc/Room-Dimensions.pdf)
- [Fordham: McKeon FAQ](https://www.fordham.edu/student-life/living-on-campus/living-on-campus-at-lincoln-center/mckeon-hall/frequently-asked-questions/)
- [Messiah: Naugle Hall](https://www.messiah.edu/residence-life/pages/naugle_hall-3)
- [Richmond: South Court](https://residencelife.richmond.edu/housing/upperclass/south-court.html)
- [Oregon State Cascades: floor plans](https://osucascades.edu/housing/floor-plans)
- [Baylor: room details](https://cll.web.baylor.edu/resources/room-details)
- [Rhodes: Robinson dimensions](https://rhodes.edu/sites/default/files/Robinson_Dimensions.pdf)
- [Colorado School of Mines: room dimensions](https://residence-life.mines.edu/room-dimensions-and-furniture/)
- [Minnesota State Mankato: standard single](https://mankato.mnsu.edu/university-life/housing/residential-life/rooms/standard-rooms/standard-single-room/)
- [Loyola Chicago: standard furniture](https://www.luc.edu/reslife/resources/standarduniversityfurniture/)
- [Ohio State: furniture dimensions](https://housing.osu.edu/documents/Residence%20Hall%20Room%20Furniture%20Dimensions.docx)
- [UNC Charlotte: furniture dimensions](https://housing.charlotte.edu/campus-living/about-your-room/furniture-dimensions)
- [Syracuse: furnishings and layouts](https://housingmealplans.syr.edu/residential-facilities/residential-features/)
