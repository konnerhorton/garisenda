# Status

**Next:** M5, real geometry: tunnel alignments with stationing, assets as polylines (footprints included), the `Site`, the trough per segment, the builders on real alignments and the plan figure (SPEC §12.4). It may split, utilities then buildings.

Last checkpoint: 2, after Loganathan & Poulos (1998), 2026-11-15, `b221932`.

## In progress
- **What a result can't vouch for** (`unchecked-limits`, `docs/work/unchecked-limits.md`): build steps 1–3 done, last
  commit `755b378` (the end flag in the pipe checks).
- **First step:** plan step 4 on Sonnet, the docs: build the site, read every example output, lengthen any example's
  utility that is end-flagged by mistake. Then step 5 (Opus) closes out, including the 🟡 in "Notes from the build".

## Open
- **Decided, not built:** a warning on a result where no validity range was checked (SPEC §5.2); each input's unit and how it was given in the summary (SPEC §6); the flag for an asset that ends where the trough is still significant, with a provisional 3 m margin (SPEC §8.3, TODO #15).
- **Sources not verified:** the transverse trough's (TODO #2); the building method's originals (TODO #7); the originals of Oteo's width, cited through the authors' own restatements (TODO #33). Results are for trying the library, not for design.
- **Checkpoint 1's review items:** TODO #26.

## Done
- **M0** (2026-11-02): scaffolding, CI, release to PyPI on a tag.
- **M1** (2026-11-03): (a) the transverse surface trough and the input rules; (b) the station-and-offset builder, the movement profile and the result; (c) the first figures, `gs.sweep` and the docs site.
- **M2** (2026-11-04): (a) several tunnels by superposition; (b) movements below the surface.
- **M3** (2026-11-06): (a) continuous pipes; (b) jointed pipes. The spreadsheet comparison was dropped; checking a real crossing another way is TODO #14.
- **TODO quick fixes** (#18, #20, #21, #24) and **published text and input names** (#19, #22) (2026-11-10).
- **M4** (2026-11-10): (a) building damage, from Mair, Taylor & Burland (1996); (b) the building figures and the buildings guide.
- **Oteo's trough width at depth** (2026-11-14): Oteo et al. (2003)'s two methods replace the linear width (TODO #28).
- **Loganathan & Poulos (1998)** (2026-11-15): their closed-form source for clay, below the crown too, with presets for β and ν.
- **Horizontal movement** (2026-11-27): a required method on the Gaussian troughs, `constant_volume()` or `toward_axis()`, or `None` for settlement only, with the checks that need it undetermined.

Releases: `CHANGELOG.md`. Every merge: `git log --first-parent main`.
