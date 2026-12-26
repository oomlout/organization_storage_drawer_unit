# Drawer unit archive

This folder preserves the earlier source stages, generator entry points, manufactured files, release locks, test suites, previews and design notes. Relative paths used by the original historical tools are retained here. For ordinary production use the [current make-all instructions](../README.md).

| Location | Contents |
| --- | --- |
| [Earlier V210 catalogue](v210_flat/README.md) | Snapshot before the layered workshop. Includes the previous planner, 68 part folders, 3 mm printed panels and alternative 6 mm beams. The retired originals are preserved under [retired](v210_flat/retired). |
| [V210 beams before face labels](v210_beams_before_face_labels/parts) | The former gap-only IDs for 3 mm faces and the loose 6 mm beam from the 214 folder. The [current beam table](../README.md#joiner-beams) lists both thicknesses. |
| [V9 and V10 catalogue](v9_v10/README.md) | Frozen generators, 76 published parts, planner configurations and tests. [Checksums](v9_v10/checksums.json) cover the original snapshot. A later [saved edge-spacer project](v9_v10/saved_projects/staggered_edge_spacer_6_mm_face_v10/3dpr_layered.3mf) is kept separately. |
| [V8 catalogue and files](v8/README.md) | Frozen 6 mm faces, mating hardware, outputs and generators from commit `781f521`. [File checksums](v8/checksums.json). |
| [AGENTS.md](AGENTS.md) | Original project history and instructions as they stood before migration |
| [parts](parts) and [parts_source](parts_source) | Final V7 parts and definitions, including the former 1×2 and 4×12 |
| [navigation_oobb](navigation_oobb) | Pre-migration catalogue navigation |
| [working_oomp_populate.py](working_oomp_populate.py) | Original historical part definitions |
| [releases](releases) and the versioned validation folders | Frozen releases, measurements, snapshots and fit reports |
| [parts_old_1_manifest.json](parts_old_1_manifest.json) | Original per-file checksums for the earlier archived catalogue, source and navigation |
| [v7_catalogue_sha256.json](v7_catalogue_sha256.json) | SHA-256 checksums for the 3,434 files in the pre-migration catalogue, source and navigation |

ZIP bundles were removed from the checkout. The verification scripts check the individual files against their original hashes. Historical generation scripts are retained as source snapshots.

Run these commands **from this folder** to check the archive and run the historical geometry-source tests. To experiment with an older generator, work in a separate copy of the archive.

```powershell
python verify_v7_catalogue.py
python action_archive_parts_1.py
python -m unittest discover -s tests
```

## Using the archive after a move

The V7 validation preview SCADs carry the geometry from the matching revision inline. Open them directly in OpenSCAD. Their source comments identify the archived inputs.

Frozen OOMP records and run logs retain the locations recorded when they were created. To reuse an old record with a tool that reads its saved label template or parts directory, copy the desired part folders into `parts` in a separate working directory and copy `source_file` alongside it. Then run the following command using the script in this archive. It refreshes the three location fields in the working copy and checks that their destinations exist.

```powershell
python relocate_working_copy.py C:/path/to/working-copy
```
