# Mission

**We make it fast and affordable to get a designer dorm room.**

We sell ready-made digital design packages for real dorm rooms. Each package is a
designer look with a photoreal preview, a layout drawn to scale, and a shopping list
where every item links straight to the retailer. Our designs are AI-generated and
measured against the room sizes most schools actually use, so students get a
professional result for the price of one throw pillow instead of hiring a designer.

## The one-sentence version

> Thousands of designer dorm rooms, already sized for yours: pick a look, click to
> shop, move in.

## What we do

1. **Design for the rooms students actually get.** We studied published room sizes
   and grouped them into five standard layouts that between them cover most US
   residence-hall rooms (see `docs/research/dorm-room-layouts.md`). Every design is
   built on one of those five, using the furniture the school already provides
   (Twin XL bed, desk, dresser, wardrobe). Students decorate around that furniture;
   they don't replace it.
2. **Offer more choice than anyone else.** Competitors hand-design a few dozen
   rooms. Our generation engine pairs every layout with every look and every
   variation, so we can offer hundreds, then thousands, of finished designs.
3. **Make every design shoppable.** Each package includes:
   - A photoreal render of the finished room, from several angles
   - A floor plan drawn to scale
   - A shopping list with items sized to fit (Twin XL bedding, a rug that fits the
     open floor, curtain lengths that suit the window)
   - Affiliate links to the retailer for each item
   - Price options at three levels: Save, Mid and Splurge
4. **Keep it dorm-legal.** Items use no-damage hanging, are rated for flame
   resistance where schools ask for it, and avoid banned items such as halogen lamps
   and anything needing nails.

## How we look and sound

Calm, natural and timeless: the light, layered-neutral editorial style of
Pure Salt Interiors, applied to a student budget. Lots of white space, warm neutrals,
serif headlines and natural light in every photo. We want parents and students alike
to trust us. We are not trying to look like a dorm-sticker store.
(See `docs/brand/style-direction.md`.)

## How we make money

- **Package sales.** Digital packages at an impulse-buy price.
- **Affiliate commission.** Every product link earns a commission (Amazon
  Associates, Target, Wayfair, Pottery Barn Teen and others).
- Later: room-mate bundles that match both sides of a room, schools'
  exact room dimensions, and custom designs generated to order.

## What we're building first

The **room generation engine** (`engine/`). It combines a standard layout, a look
described in plain text, and a variation seed into a finished design: render
prompts, renders, a floor plan, and a shopping list sized to the room. Everything
else, including the storefront, depends on it producing designs in volume.
