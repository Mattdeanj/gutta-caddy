# Notes for AI assistants

More than one assistant works on this repository (Claude and ChatGPT), so keep it easy for the next one to pick up.

1. Read `README.md` for the current state, the owner's decisions and the open items, then `docs/HANDOFF.md` for the geometry and the reasons behind it.
2. The gating step is a real print of `slider-tests/v6/`. Nothing has been printed or sliced yet. Do not treat click feel, spring stiffness or support behaviour as verified.
3. Do not change the V13 body or anything in `print_files/` or `originals/` until the slider test has picked a slider, unless the owner asks.
4. Never overwrite an earlier test plate. Add a new `slider-tests/vN/` folder with the 3MF, a preview image and the scripts that made it, and add a row to the slider test history in `README.md`.
5. Respect the owner decisions in `README.md` (one-colour sliders, no second plastic, PLA for now, no reopening declined review items). Show a preview or options before changing branding.
6. Build needs `manifold3d<4`. The scripts under `slider-tests/` have hard-coded `/tmp` paths, described in `README.md`.
7. Work on a branch and open a pull request. Update the README status table and date when the state changes. Keep personal details and credentials out of the repository; it is public.
