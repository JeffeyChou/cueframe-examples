# CueFrame examples — agent contract

This repository holds finished CueFrame projects. CueFrame itself is the `cueframe/` submodule;
its frame determinism contract applies to each scene. See `cueframe/AGENTS.md` when editing render code.

## Adding an example

1. `pnpm exec cueframe new examples/<name>` (or `--template deck`), or create the folder by hand:
   `package.json`, `timeline.ts`, `scenes/`, `tsconfig.json` extending `../../tsconfig.base.json`.
2. Import CueFrame's recipes as `@cueframe/recipes/<name>`, helpers shared with other examples from
   `kits/` (`kits/README.md`) by a relative path; a helper only your piece uses goes in its `lib/`.
   Copy one into the project only to change it. A film in one of the looks starts from its bible in
   `kits/styles/`; restyling one follows "Make a style your own" in `kits/README.md`.
3. Large binaries (fonts over ~1 MB, audio, video, rendered plates) are never committed: add them
   to `.gitignore` and to `scripts/fetch-fonts.sh` or the example's `make.sh`. Material somebody
   else made (footage, images, recordings, data) needs an entry in `data/sources.json` and a passing
   `cueframe-py credits`; the `sourcing` skill says where to find it and how to read its licence.
4. A `README.md` with what the piece is and the commands that build it, from the repository root.
   Files it imports from `build/` go in its `package.json` as `"cueframe": { "generated": [...],
   "needs": "..." }`.
5. A `preview.webp` (3–7 s of the finished film; settings in README.md) and a cell in README.md's
   gallery. Pick a stretch without footage under a restricted licence.
6. `pnpm check <name>` passes, and you looked at the stills yourself.

## Framework changes

Fix framework defects in the owning repository with a focused regression. Local edits, builds and previews can proceed directly. Update a submodule pointer only to a commit available to other clones. Reinstall that submodule when its lockfile changes and run the affected examples. For a release-wide bump, build the declared assets and run `pnpm check --strict`.
