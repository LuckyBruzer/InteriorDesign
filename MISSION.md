# Mission

**We help short-term rental owners launch beautiful, high-booking properties quickly
and without hiring a designer.**

We sell ready-made digital design packages for Airbnb, VRBO and other vacation and
investment properties. Each package is a complete, designer-styled property: a
photoreal render of every room, room-by-room plans drawn to scale, and a shopping
list for the whole property with every item linked to the retailer. That covers
furniture, bedding with spares for turnovers, kitchen, bath, safety and tech. Our
designs are AI-generated and sized for the property types that make up most rental
listings, so a host can go from closing to a listing ready to photograph in weeks.

## The one-sentence version

> Thousands of booking-ready rental designs, already sized for your property: pick a
> look, click to buy everything, list it.

## The problem
- Furnishing a rental is expensive and slow. A typical 2-bedroom needs more than 100
  items, and getting the design wrong costs bookings and nightly rate for years.
- A full-service STR designer charges thousands of dollars in fees and has a waiting list.
- Do-it-yourself results look generic in search results, and design and photos are
  what guests click on first.

## What we do
1. **Design for the properties investors actually buy.** Five standard property types
   cover most short-term rental listings: Urban Studio, One-Bedroom Condo (the most
   common city listing), Two-Bedroom Condo, Three-Bedroom House and A-Frame Cabin.
   Each comes in a standard layout and a max-sleeps layout. See
   `docs/research/str-property-layouts.md`.
2. **Offer more choice than anyone else.** Competitors hand-design a few dozen looks.
   Our engine pairs every property type and layout with every look and every
   variation, so we can offer far more finished designs than anyone could draw by hand.
3. **Make every design shoppable, end to end.** Each package includes:
   - Listing-style renders of every room, including a hero shot
   - Room-by-room furniture plans drawn to scale
   - A whole-property shopping list with sizes worked out for you: rugs sized to each
     room, curtain panel counts, TV size for the viewing distance, mattress sizes,
     place settings and towels for the number of guests
   - Affiliate links for every item, at Save, Mid and Splurge budgets
4. **Design for how rentals really get used.** Performance fabrics, solid frames and
   anchored dressers. Three sheet sets per bed and white, bleachable linens.
   Smoke and CO alarms, a smart lock and a privacy-safe noise monitor. Each design has
   a "signature moment" built to be the first listing photo.

## How we look and sound
Calm, natural and timeless: the light, layered-neutral editorial style of
Pure Salt Interiors. The tone is confident and aware of return on investment. We talk
about bookings, nightly rate and reviews as well as looks. See
`docs/brand/style-direction.md`.

## How we make money
- **Package sales** to hosts, investors and property managers. A whole-property
  design costs a small fraction of a designer's fee.
- **Affiliate commission** on the furnishing purchase, which runs to thousands or
  tens of thousands of dollars per property (Amazon, Wayfair, Target, Article,
  West Elm, Crate & Barrel and others).
- Later: property-manager subscriptions, designs sized to a specific floor plan,
  and done-for-you setup with local installers.

## What we're building first
The **room generation engine** (`engine/`). It combines a property layout, a look
described in plain text, and a variation seed into a finished design: render prompts
for the listing shot list, renders, floor plans, and a whole-property shopping list.
Everything else, including the storefront, depends on it producing designs in volume.
