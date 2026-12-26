"""Build V210 source records, CAD, print kits, fit reports and illustrated assembly guides."""
import argparse
from working import run
from working_oomp_populate import get_current_options, LASER_ARRAYS, BEAM_GROUPS, STAGGERED


def main(**kwargs):
    run(**kwargs)


def cli(default_stl=True):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=[o["variant"] for o in get_current_options()] + [LASER_ARRAYS,*BEAM_GROUPS,*STAGGERED,"wrap-hardware","wraps"], help="Default: the complete catalogue")
    parser.add_argument("--output-dir", help="Output root for parts_source, parts and navigation_oobb")
    parser.add_argument("--no-stl", action="store_true", help="Emit editable SCAD and laser DXFs only")
    parser.add_argument("--docs-only",action="store_true",help="Refresh guides from published manufacturing files")
    args = parser.parse_args()
    if args.docs_only:
        main(part=args.part,output_dir=args.output_dir,run_oomp_populate=False,run_oomp=False,run_scad=False)
        return
    main(part=args.part, output_dir=args.output_dir, generate_stl=default_stl and not args.no_stl)


if __name__ == "__main__":
    cli()
