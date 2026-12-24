# Rue Docs

Documentation for [Rue Lang](https://rue-lang.com), built using [Docusaurus](https://docusaurus.io/).

## Requirements

- Node.js 24 (see `.nvmrc`)
- pnpm 12 (pinned via `packageManager` in `package.json`)

## Installation

```bash
pnpm install
```

## Local Development

```bash
pnpm start
```

This command starts a local development server and opens up a browser window. Most changes are reflected live without having to restart the server.

## Build

```bash
pnpm build
```

This command generates static content into the `build` directory and can be served using any static contents hosting service.

## Checks

CI runs these on every pull request:

```bash
pnpm prettier
pnpm typecheck
pnpm build
```

CI also checks the Rue examples in the docs, with the released Rue CLI at the version in `.rue-version`. To run the check locally, install that version (`cargo install rue-cli --version <version>`) and run:

```bash
pnpm check:rue-examples
```

The docs also describe what's been merged since that release, up to the commit in `.rue-unreleased`, and mark it as **Unreleased**. CI runs the check a second time with a CLI built from that commit, which includes the ` ```rue unreleased ` blocks that the release can't compile:

```bash
cargo install rue-cli --git https://github.com/xch-dev/rue --rev "$(cat .rue-unreleased)" --root /tmp/rue
pnpm check:rue-examples --unreleased --rue /tmp/rue/bin/rue
```

Every ` ```rue ` block must compile without errors or warnings, pass its tests, and be formatted the way `rue fmt` formats it. See `scripts/check-rue-examples.py` for the info strings (such as ` ```rue ignore `) that change what's checked for a block.

## Updating for a Rue release

The docs describe the Rue version in `.rue-version`, and the unreleased changes up to the commit in `.rue-unreleased`. The `update-rue-docs` skill in `.claude/skills` updates them for a new release: run `/update-rue-docs [version]` in Claude Code.
