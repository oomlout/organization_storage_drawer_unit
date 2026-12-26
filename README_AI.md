# V210 source map

The workshop uses the project_base pattern of declarative part folders, a stage coordinator, CAD dispatch by role and publication after manufacturing. The project keeps OOBB, OOMP and the existing laser generator as its production backend.

| Stage | Responsibility |
| --- | --- |
| [Definitions](config/part_details) | One working.yaml per active print or named cabinet. The folder is its full taxonomy ID. Laser arrays keep the existing config/&lt;id&gt; convention. |
| [Population](working_oomp_populate.py) | Resolve the [shared profile](v210_profile.yaml), [definitions](part_details.py), pot container and current beam options. |
| [Planning](modular_layout.py) | Validate the name and grid. Calculate panel repeats, rail positions, edge runs, plywood, fixings and quantities. The web preview uses this function too. |
| [OOMP](working_oomp.py) | Materialise the selected IDs. |
| [Manufacturing](manufacturing.py) | Dispatch through [working_cad](working_cad.py). [Solids](working_scad.py) and [cutouts](working_scad_container_cutout.py) use the OOBB interface. |
| [Wrap](drawer_components/modular_wrap.py) | Collect only the parts used, check [placements](drawer_components/placement.py), then build local assembly sources, [drawings](working_svg.py), [Blender views](presentation/render_wrap.py) and Bambu plates. |
| [Publication](working_action.py) | Build [booklets](presentation/wrap_book.py), [contact sheets](presentation/wrap_contact.py), part guides and the landing page. |
| [Local planner](webserver/routes/wrap_planner.py) | Save a named setup, launch make-all, report progress and serve individual files. [Laser planning](webserver/routes/planner.py) shares the build lock. |

Use [BUILD.md](BUILD.md) for dependencies and commands. Edit sources before regenerating. The historical catalogue is isolated in [history](history/README.md). The shelf repository supplies the two corner hands. The 214 pot reference is an estimated model from the packaging library. Actual pots, printer compensation, wood thickness and mounting loads need a physical trial.
