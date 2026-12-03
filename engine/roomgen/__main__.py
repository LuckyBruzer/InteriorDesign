"""roomgen CLI.

Examples:
  python -m roomgen list
  python -m roomgen generate --layout std-double --aesthetic coastal-calm --variants 3
  python -m roomgen batch --variants 2                       # every layout x arrangement x aesthetic
  python -m roomgen bases --layout std-double --render openai # neutral reference renders
  python -m roomgen generate -l std-double -a coastal-calm --render openai --use-base --cameras hero
  python -m roomgen aesthetic new "70s surf shack, terracotta and sun-faded denim" --id surf-shack
  python -m roomgen lookbook
"""
from __future__ import annotations

import argparse
from pathlib import Path

from . import generator, loader, lookbook, renderers, variations

DEFAULT_OUT = Path(__file__).resolve().parent.parent / "output"


def _common(p):
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    p.add_argument("--render", choices=["none", "openai", "replicate"], default="none")
    p.add_argument("--use-base", action="store_true", help="use bases/ renders as geometry reference")
    p.add_argument("--cameras", nargs="*", help="limit to camera ids (hero reverse bed desk)")
    p.add_argument("--tier", choices=["save", "mid", "splurge"], default="mid")
    p.add_argument("--variants", type=int, default=1)
    p.add_argument("--start-seed", type=int, default=1)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="roomgen")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list")

    g = sub.add_parser("generate")
    g.add_argument("-l", "--layout", required=True)
    g.add_argument("-a", "--aesthetic", required=True)
    g.add_argument("--arrangement")
    _common(g)

    b = sub.add_parser("batch")
    b.add_argument("--layouts", nargs="*")
    b.add_argument("--aesthetics", nargs="*")
    b.add_argument("--all-arrangements", action="store_true", default=True)
    _common(b)

    bs = sub.add_parser("bases")
    bs.add_argument("-l", "--layout", required=True)
    bs.add_argument("--arrangement")
    bs.add_argument("--out", type=Path, default=DEFAULT_OUT)
    bs.add_argument("--render", choices=["none", "openai", "replicate"], default="none")
    bs.add_argument("--cameras", nargs="*")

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
        print("LAYOUTS")
        for l in loader.layouts().values():
            print(f"  {l.id:16} {l.name:16} {l.width / 12:.0f}'x{l.length / 12:.0f}'  arrangements: "
                  f"{', '.join(a.id for a in l.arrangements)}")
        print("AESTHETICS")
        for a in loader.aesthetics().values():
            print(f"  {a.id:16} {a.name:16} ~{variations.max_unique_variants(a):,} combos/arrangement  {a.tagline}")
        n_arr = sum(len(l.arrangements) for l in loader.layouts().values())
        total = sum(variations.max_unique_variants(a) for a in loader.aesthetics().values()) * n_arr
        print(f"\nCatalog ceiling with current data: ~{total:,} distinct designs")

    elif args.cmd in ("generate", "batch"):
        r = renderers.get(args.render)
        if args.cmd == "generate":
            arrs = [args.arrangement] if args.arrangement else [None]
            jobs = [(args.layout, arr, args.aesthetic) for arr in arrs]
        else:
            ls = args.layouts or list(loader.layouts())
            aes = args.aesthetics or list(loader.aesthetics())
            jobs = [(l, arr.id, a) for l in ls for arr in loader.get_layout(l).arrangements for a in aes]
        count = 0
        for layout_id, arr_id, aes_id in jobs:
            for seed in range(args.start_seed, args.start_seed + args.variants):
                d = generator.build(layout_id, aes_id, seed, arr_id, tier=args.tier)
                path = generator.write(d, args.out, r, use_base=args.use_base, cameras=args.cameras)
                count += 1
                print(f"✓ {d.id}  ${d.estimated_total[0]}-{d.estimated_total[1]}  -> {path}")
        lookbook.build(args.out)
        print(f"\n{count} designs written. Lookbook: {args.out / 'index.html'}")

    elif args.cmd == "bases":
        paths = generator.render_bases(args.layout, args.arrangement, args.out, renderers.get(args.render), args.cameras)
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
