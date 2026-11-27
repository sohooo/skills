# Signal demo review

Checked on 2026-11-27. Eight slides; slide 4 has two code reveals.

## Completed

- All eight slides inspected in the browser at 1280 × 720; screenshots in `previews/`.
- Forward controls, keyboard backward navigation, reverse fragment state, overview and direct slide links exercised.
- Local stylesheets and scripts confirmed; font loading completed; no browser console warnings/errors observed.
- Print view generated eight pages. Every slide has a 1600 × 900 content canvas; positioned content stayed inside those bounds; both fragments were visible. Actual PDF export was not performed.
- Generator and validator passed six standard-library behavioral tests, including relocation of the installed skill and generated output, refusing overwrite, rejecting external/missing assets, duplicate scene IDs and corrupted vendor files.
- Skill-creator validator and JavaScript syntax check passed.

## Limits of this environment

The browser tool blocks `file://` navigation, so direct-file viewing was not exercised. Network-disabled/empty-cache and reduced-motion emulation were unavailable; offline behavior is supported by bundled resources and static reference/checksum checks, not a claimed network-disabled browser run. The speaker popup could not be inspected in the embedded browser. Verify those modes in a normal browser before relying on them for a live presentation.

The browser preview uses a localhost server. It is optional for normal viewing, and required for the separate speaker-notes window. The runtime uses classic scripts and no external slide fetches to support direct-file use.
