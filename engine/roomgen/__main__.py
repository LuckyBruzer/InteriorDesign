"""roomgen CLI.

Examples:
  python -m roomgen list
  python -m roomgen generate -p two-bed -a coastal-calm --variants 3
  python -m roomgen batch --variants 2                          # every property x arrangement x aesthetic
  python -m roomgen bases -p two-bed --render openai             # neutral reference renders per room
  python -m roomgen generate -p two-bed -a coastal-calm --render openai --use-base --shots living:wide primary
  python -m roomgen aesthetic new "lakeside Scandinavian with navy and birch" --id lake-scandi
  python -m roomgen lookbook
"""
from __future__ import annotations

import argparse
from pathlib import Path

from . import generator, loader, lookbook, renderers, variations

DEFAULT_OUT = Path(__file__).resolve().parent.parent / "output"
RENDERERS = ["none", "openai", "replicate"]


def _common(p):
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    p.add_argument("--render", choices=RENDERERS, default="none")
    p.add_argument("--use-base", action="store_true", help="use bases/ renders as the geometry reference")
    p.add_argument("--shots", nargs="*", help="limit renders to shot keys (living:wide) or room ids (primary)")
    p.add_argument("--tier", choices=["save", "mid", "splurge"], default="mid")
    p.add_argument("--variants", type=int, default=1)
    p.add_argument("--start-seed", type=int, default=1)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="roomgen")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")

    g = sub.add_parser("generate")
    g.add_argument("-p", "--property", required=True)
    g.add_argument("-a", "--aesthetic", required=True)
    g.add_argument("--arrangement")
    _common(g)

    b = sub.add_parser("batch")
    b.add_argument("--properties", nargs="*")
    b.add_argument("--aesthetics", nargs="*")
    _common(b)

    bs = sub.add_parser("bases")
    bs.add_argument("-p", "--property", required=True)
    bs.add_argument("--arrangement")
    bs.add_argument("--out", type=Path, default=DEFAULT_OUT)
    bs.add_argument("--render", choices=RENDERERS, default="none")
    bs.add_argument("--shots", nargs="*")

    ae = sub.add_parser("aesthetic")
    ae_sub = ae.add_subparsers(dest="action", required=True)
    n = ae_sub.add_parser("new")
    n.add_argument("brief")
    n.add_argument("--id")
    n.add_argument("--overwrite", action="store_true")

    lb = sub.add_parser("lookbook")
    lb.add_argument("--out", type=Path, default=DEFAULT_OUT)

    args = ap.parse_args(argv)

    if args.cmd == "list":
        print("PROPERTIES")
        for p in loader.properties().values():
            arrs = ", ".join(f"{a.id} (sleeps {a.sleeps})" for a in p.arrangements)
            print(f"  {p.id:16} {p.name:22} ~{p.sqft:,} sq ft  {arrs}")
        print("AESTHETICS")
        for a in loader.aesthetics().values():
            print(f"  {a.id:16} {a.name:18} ~{variations.max_unique_variants(a):,} combos/arrangement  {a.tagline}")
        n_arr = sum(len(p.arrangements) for p in loader.properties().values())
        total = sum(variations.max_unique_variants(a) for a in loader.aesthetics().values()) * n_arr
        print(f"\nCatalog ceiling with current data: ~{total:,} distinct designs")

    elif args.cmd in ("generate", "batch"):
        r = renderers.get(args.render)
        if args.cmd == "generate":
            jobs = [(args.property, args.arrangement, args.aesthetic)]
        else:
            ps = args.properties or list(loader.properties())
            aes = args.aesthetics or list(loader.aesthetics())
            jobs = [(p, arr.id, a) for p in ps for arr in loader.get_property(p).arrangements for a in aes]
        count = 0
        for prop_id, arr_id, aes_id in jobs:
            for seed in range(args.start_seed, args.start_seed + args.variants):
                d = generator.build(prop_id, aes_id, seed, arr_id, tier=args.tier)
                path = generator.write(d, args.out, r, use_base=args.use_base, shots=args.shots)
                count += 1
                print(f"✓ {d.id}  sleeps {d.sleeps}  ${d.estimated_total[0]:,.0f}-{d.estimated_total[1]:,.0f}  "
                      f"{len(d.prompts)} shots  -> {path}")
        lookbook.build(args.out)
        print(f"\n{count} designs written. Lookbook: {args.out / 'index.html'}")

    elif args.cmd == "bases":
        paths = generator.render_bases(args.property, args.arrangement, args.out, renderers.get(args.render), args.shots)
        for p in paths:
            print(f"✓ {p}{'' if p.exists() else '  (prompt only: ' + str(p.with_suffix('.txt')) + ')'}")

    elif args.cmd == "aesthetic":
        from .aesthetic_expander import expand
        a = expand(args.brief, args.id)
        path = loader.save_aesthetic(a, overwrite=args.overwrite)
        print(f"✓ saved {a.name} -> {path}")

    elif args.cmd == "lookbook":
        print(lookbook.build(args.out))


if __name__ == "__main__":
    main()
