"""Run the V210 population, OOMP and SCAD stages in order."""
from contextlib import chdir
from pathlib import Path


def run(*, output_dir=None, part=None, run_oomp_populate=True, run_oomp=True,
        run_scad=True, generate_stl=True, **kwargs):
    import working_oomp_populate as population
    import working_oomp
    import working_scad

    project = Path(__file__).resolve().parent
    root = Path(output_dir).resolve() if output_dir is not None else project
    if root.is_relative_to(project / "history"):
        raise ValueError("Choose an output directory outside the historical archive")
    selected = population.selected_options(part)
    root.mkdir(parents=True, exist_ok=True)
    with chdir(root):
        if part and run_scad and any(r["part_role"]=="modular_wrap" for r in selected):
            ids={key for r in selected for key in r.get("catalog",{}).values()}
            for dep in population.get_current_options():
                key=population.record_id(dep)
                if key not in ids:
                    continue
                folder=Path("parts")/key
                import yaml
                src=folder/"working.yaml"
                if (not src.is_file() or not (folder/("3dpr.stl" if generate_stl else "3dpr.scad")).is_file()
                    or dep["kind"].startswith("corner_l") or yaml.safe_load(src.read_text(encoding="utf8"))["oobb_details"]!=dep):
                    run(part=dep["variant"],output_dir=root,generate_stl=generate_stl)
        if run_oomp_populate:
            population.main(part=part)
        if run_oomp:
            working_oomp.main(part=part)
        if run_scad:
            working_scad.main(part=part, generate_stl=generate_stl)
        if generate_stl and kwargs.get("run_action",True):
            import working_action
            working_action.main(part=part,recheck=not run_scad)


main = run

if __name__ == "__main__":
    from action_make_all import cli
    cli()
