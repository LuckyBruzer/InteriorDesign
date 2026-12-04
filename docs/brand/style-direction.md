# Brand & Site Style Direction

Business model like The Vogue Room (shoppable digital design packages), applied to
short-term rental and investment properties. Look and feel like Pure Salt Interiors
(relaxed, natural, editorial).

> Note: this session's network could not reach thevogueroom.co or
> puresaltinteriors.com, so the details below come from Pure Salt's published
> brand language ("Relaxed & Timeless", "Effortless Living, Elegantly Designed",
> fresh clean palette, layered neutrals, artisan textiles, nature-inspired
> accessories). Before building the storefront, check them against the live
> sites and adjust the hex values to match.

## Tone of voice
- Relaxed, warm and confident. Short sentences. No exclamation marks, no hype.
- Write for an investor and a host at the same time: what it looks like, and why it
  performs (it photographs well, it survives turnovers, it fits the budget, it
  sleeps the group).
- Words we use: *effortless, layered, natural, considered, booking-ready, guest-proof*.
- Lead with results, not adjectives: "Sleeps 8. Furnish it for $19k. Built around a
  hero photo."

## Palette (starting values, check against the live site)
| Token | Hex | Use |
|---|---|---|
| `--salt` | `#F7F4EF` | Page background (warm white) |
| `--linen` | `#EFE9E1` | Section backgrounds, cards |
| `--sand` | `#DCD2C4` | Borders, dividers |
| `--driftwood` | `#A39684` | Secondary text, icons |
| `--ink` | `#2E2C29` | Body text, headlines |
| `--sage` | `#9EA78F` | Quiet accent, tags |
| `--sea` | `#8FA3AD` | Link hover, coastal accent |

## Typography
- Headlines: an elegant, low-contrast serif (try *Cormorant Garamond* or
  *Gilda Display*; licensed option: *Canela*).
- Body and navigation: a clean geometric sans (*Jost* or *Montserrat*). Navigation
  and labels in small capitals with wide letter-spacing (0.15em).
- Generous line height (1.6–1.7), large headline sizes, plenty of space between
  sections.

## Photography and renders
- Bright, soft daylight, as if the room is lit by the window. No harsh flash.
- Shot like a listing: a hero image (the signature moment), then a wide shot of each
  room, then close-ups. The engine already generates this shot list.
- The engine's `photography` field in every look already asks for this, so
  renders and the site match.

## Page layout
- Full-width photo at the top with a short serif headline and a single button.
- Grid of designs: 3 across on desktop, 1 on mobile, with lots of white space.
  Each card shows the hero photo, the design name, property type, sleeps, and the
  cost to furnish.
- Design page: listing-photo gallery, a stats row (bedrooms, baths, sleeps, sq ft,
  cost to furnish), "Books best with" (target guests and markets), the room-by-room
  plan, the shopping list grouped by room with subtotals, and a Save / Mid / Splurge
  switch.
- Main navigation: Shop Designs · By Property · By Aesthetic · How It Works ·
  For Property Managers · Journal.
