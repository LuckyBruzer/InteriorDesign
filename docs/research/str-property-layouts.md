# Short-Term Rental Property Layouts: what most listings have in common

Goal: find the 3–5 property types and room sizes that most US short-term rental
listings fall into, so each AI design is built on a property that most hosts and
investors can actually copy.

Status: first pass (December 2026) using AirDNA market pages, RentCafe apartment
sizes, Census home-size data and typical room sizes. Raw numbers are in
`engine/roomgen/data/research/str_benchmarks.csv`.

## 1. What hosts are actually listing

**Whole homes dominate.** AirDNA puts entire-place rentals (houses and apartments) at
**89% of US listings**, with private rooms at 11%. Hosts are furnishing whole
properties, not single rooms, so packages have to cover the whole property.

**In cities, 1-bedroom units are the most common listing, and 2-bedrooms are second.**

| Market | 1BR share | 2BR share |
|---|---|---|
| Boston | about 67% | — |
| Los Angeles | 60.5% | 20.7% |
| Miami | 57.7% | 21.4% |
| Washington, DC | 55.4% | 25.3% |
| Atlanta | 50.3% | 21.6% |

**In leisure and suburban markets, larger homes take over:**
- **Mesa, AZ:** 1BR is only 31%, with 2BR and 3BR close behind.
- **San Bernardino:** 3BR is the top unit type at 31%.
- **Åre (a ski resort):** 3BR leads at 35.3%.

Mountain and lake markets are full of 2BR cabins and A-frames, which are also the
most photographed property type on Airbnb.

## 2. Property sizes

| Type | Typical size | Source |
|---|---|---|
| Studio | about 460 sq ft | RentCafe 2025 |
| 1-bedroom apartment | about 735 sq ft | RentCafe 2025 |
| 2-bedroom apartment | about 1,095 sq ft | RentCafe 2025 |
| New single-family home (median) | about 2,150 sq ft | Census and Harvard JCHS 2024 |
| 3BR/2BA house (older stock, common in rental markets) | about 1,300–1,800 sq ft | Estimate, below the new-build median |

Typical room sizes (from retail and industry guides):

| Room | Size |
|---|---|
| Living room | 12' × 18' (range 12' × 16' to 15' × 20') |
| Primary bedroom | 12' × 14' to 16' × 16' |
| Secondary bedroom | 10' × 12' |

## 3. The 5 standard properties (what the engine uses)

| ID | Name | Size | Layouts (sleeps) | Covers |
|---|---|---|---|---|
| `studio` | Urban Studio | about 460 sq ft | queen + sleeper (4) | studios and micro-units 400–550 sq ft |
| `one-bed` | One-Bedroom Condo | about 735 sq ft | standard (4), max-sleeps with two queens (6) | 1BR/1BA 600–850 sq ft: **the most common city listing** |
| `two-bed` | Two-Bedroom Condo | about 1,095 sq ft | king + queen (6), bunk room (8) | 2BR/2BA 950–1,250 sq ft |
| `three-bed-house` | Three-Bedroom House | about 1,500 sq ft + patio | king/queen/twins (8), two queens + bunks (12) | 3BR/2BA homes 1,300–1,800 sq ft |
| `cabin` | A-Frame Cabin | about 950 sq ft + loft + deck | queen/bunks/loft (6), max-sleeps (10) | 2BR cabins and A-frames 800–1,200 sq ft |

**Why there are two layouts per property:** the number of guests a property sleeps
drives nightly rate and occupancy in group markets. Investors routinely choose between
a calm "standard" setup and a "max-sleeps" setup (bunk rooms, two queens, a sleeper
sofa). Every design is produced in both, and each layout's sleep count is checked
against its beds in the tests.

**How each design adapts to a real property:** layouts are stored room by room in
inches. A design carries over to a real property if each room is within about ±2' of
the standard. Rug sizes, curtain panel counts, TV size and art width are all worked
out from the room measurements, so later we can resize a design to a client's actual
floor plan.

## 4. What the shopping list covers (what makes these designs different)
- **Furniture is included.** Hosts usually start with an empty property, so the
  list covers every placed piece with its size, in a durable spec: performance fabric,
  solid frames, anti-tip anchoring.
- **Spares for turnovers.** Three sheet sets per bed, two duvet covers and two mattress
  encasements, so cleaners never wait on laundry. One spare set per bed is the minimum
  most guides recommend; three is the common industry rule of thumb.
- **Quantities that scale with guests.** Towels are 2 bath towels and 2 washcloths per
  guest, and place settings are 2 per guest. Airbnb's own minimum is one towel and one
  pillow per guest.
- **Safety and tech.** Smoke and CO alarms, a fire extinguisher, a first aid kit, a
  smart lock, a decibel-only noise monitor and mesh Wi-Fi.
- **A signature moment.** Every design names one feature to photograph for the
  listing's first image.

## 5. Gaps to fill next
- Get a national bedroom-count breakdown from AirDNA. Their public pages only give
  single-market snapshots.
- Collect real floor plans: 20 or more popular listings for each property type.
  That will confirm room sizes and which wall the windows are on.
- Find evidence on which design features measurably raise nightly rate and occupancy.
  It would make strong marketing copy.
- Consider a sixth layout: a townhouse with stairs, or a "luxury 4BR + pool" property.

## Sources
- [AirDNA: Boston supply](https://www.airdna.co/vacation-rental-data/app/us/massachusetts/boston/supply)
- [AirDNA: Washington DC supply](https://www.airdna.co/vacation-rental-data/app/us/district-of-columbia/washington/supply)
- [AirDNA: Los Angeles supply](https://www.airdna.co/vacation-rental-data/app/us/california/los-angeles/supply)
- [AirDNA: Miami supply](https://www.airdna.co/vacation-rental-data/app/us/florida/miami/supply)
- [AirDNA: Atlanta supply](https://www.airdna.co/vacation-rental-data/app/us/georgia/atlanta/supply)
- [AirDNA: Mesa supply](https://www.airdna.co/vacation-rental-data/app/us/arizona/mesa/supply)
- [AirDNA: San Bernardino supply](https://www.airdna.co/vacation-rental-data/app/py/default/san-bernardino/supply)
- [AirDNA: Åre supply](https://www.airdna.co/vacation-rental-data/app/se/default/are/supply)
- [AirDNA: best property type for Airbnb](https://www.airdna.co/blog/how-to-identify-the-best-type-of-property-for-airbnb)
- [RentCafe: national average apartment size](https://www.rentcafe.com/blog/rental-market/market-snapshots/national-average-apartment-size/)
- [Census: characteristics of new housing](https://www.census.gov/construction/chars/highlights.html)
- [BDC Network: starter homes shrinking (Harvard JCHS)](https://www.bdcnetwork.com/building-sector-reports/multifamily-housing/affordable-housing/news/55303257/size-of-starter-homes-is-shrinking)
- [Wayfair: average living room size](https://www.wayfair.com/sca/ideas-and-advice/rooms/what-is-the-average-living-room-size-T24198)
- [This Old House: average bedroom size](https://www.thisoldhouse.com/foundations/average-square-footage-of-a-bedroom)
- [HomeGuide: average bedroom size](https://homeguide.com/articles/average-bedroom-size)
- [Airbnb: prepare your space](https://www.airbnb.com/resources/hosting-homes/a/prepare-your-space-656)
- [Hospitable: Airbnb supplies](https://hospitable.com/airbnb-supplies)
- [Guesty: host checklist](https://www.guesty.com/blog/the-host-checklist-to-maximize-the-airbnb-experience/)
