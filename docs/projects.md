---
slug: /projects
---

# Projects

A Rue project is a directory with a `Rue.toml` manifest, and a directory of `.rue` source files.

You can create one with `rue init`:

```bash
rue init my-project
```

This creates the following files:

```
my-project
├── Rue.toml
└── puzzles
    └── main.rue
```

Every `.rue` file inside of the `puzzles` directory (including in subdirectories) is part of the project, and can reference the others as [modules](/docs/modules.md). A path that starts with `project::` starts at the `puzzles` directory, from any file in the project.

## Finding the Project

When you run a command such as `rue build` or `rue test`, the CLI searches for the project that the current directory (or the file you pass to it) belongs to:

1. The nearest `Rue.toml` in the directory or any of its parents is used, if there is one. So you can run commands from anywhere inside a project.
2. Otherwise, the nearest directory with a `main.rue` file is treated as the project, using the default settings.
3. Otherwise, a single `.rue` file is compiled by itself.

## Manifest

The `Rue.toml` file configures the compiler, the formatter, and which lints are reported. The `[compiler]` section is required, but all of its keys are optional. Here's what `rue init` generates:

```toml
[compiler]
version = "0.13.1"
entrypoint = "puzzles"

[formatter]
max_width = 100
indent_width = 4
single_quote = false
```

### Compiler

| Key              | Default     | Description                                                                                                                                                                            |
| ---------------- | ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `version`        | Not set     | The version of Rue that the project is written for. If it's set and doesn't match the installed version of the CLI, `rue build` and `rue test` fail.                                   |
| `entrypoint`     | `"puzzles"` | The directory (or file) containing the source code, relative to `Rue.toml`.                                                                                                            |
| `std`            | `true`      | Whether to include the [standard library](/docs/standard-library.md). Set this to `false` to only have access to [builtins](/docs/builtins.md).                                        |
| `dist_dir`       | Not set     | The directory that `rue build --all` writes compiled programs to, relative to the directory the command is run from. If it's not set, each program is written next to its source file. |
| `operand_limits` | `true`      | Target CLVM with the `LIMITS` flag, which mainnet enforces until hard fork 2. It's `false` by default in Rue 0.13.1, and with `hard_fork_2`. See [Operand Limits](#operand-limits).    |
| `hard_fork_2`    | `false`     | Target mainnet as it will be after hard fork 2. See [Hard Fork 2](#hard-fork-2).                                                                                                       |

### Formatter

| Key            | Default | Description                                                                            |
| -------------- | ------- | -------------------------------------------------------------------------------------- |
| `max_width`    | `100`   | The maximum width of a line before it's broken up.                                     |
| `indent_width` | `4`     | The number of spaces used for each level of indentation.                               |
| `single_quote` | `false` | Whether strings are written with `'` rather than `"` when neither needs fewer escapes. |

See [Formatting](/docs/formatting.md) for more details.

### Lints

The `[lints]` section sets the level of individual lints or lint groups:

```toml
[lints]
unused = "deny"
unused_binding = "allow"
```

See [Lints](/docs/lints.md) for the list of lints and how their levels are resolved.

## Targeting Mainnet

The CLVM that Chia mainnet runs changes at hard fork 2, so the compiler has two options for choosing which version of it a project targets: `operand_limits` for mainnet as it is today, and `hard_fork_2` for mainnet after the fork. They can be set in the `[compiler]` section, or for a single command with a flag, which takes precedence over `Rue.toml`. Turning both on is an error, since hard fork 2 removes the limits.

### Operand Limits

Until hard fork 2, mainnet runs programs with a `LIMITS` flag, which makes some operators fail when an operand is too long:

- `*` fails if an operand is longer than 256 bytes, or the running product gets longer than 1024 bytes.
- `/`, `%` and `divmod` fail if the dividend is longer than 256 bytes, or the divisor is longer than 1024 bytes.
- `g1_multiply` and `g2_multiply` fail if the scalar is longer than 1024 bytes.

With `operand_limits`, the compiler treats these operators as able to fail, so a release build fails under `LIMITS` exactly when the debug build does. `rue test` and `rue debug` also run programs with `LIMITS`, so they fail where mainnet would.

It's on by default. You can turn it off with `operand_limits = false`, or with `--no-operand-limits` for a single command, which makes some programs smaller:

```toml
[compiler]
entrypoint = "puzzles"
operand_limits = false
```

Without it, a program can pass its tests and still fail on mainnet today. The optimizer can also make a release build fail where the debug build succeeds (or the other way around), for example by folding constants into longer operands. So only turn it off if your operands can't get close to the limits. Typical puzzles are far from them, since amounts are at most 8 bytes and hashes are 32. See [Operand Limits](/docs/builtins.md#operand-limits) for how this affects the builtins.

[Const expressions](/docs/constants.md#const-expressions) (`const { ... }`) are evaluated without `LIMITS` either way, since they're never run on chain. The value of an ordinary `const` item can still be computed on chain, so the limits apply to it.

:::info[Unreleased]
In Rue 0.13.1, `operand_limits` is off by default, and there's no `--no-operand-limits` flag. Set `operand_limits = true` in `Rue.toml` (or pass `--operand-limits`) to turn it on. Setting it explicitly also keeps the project's target the same once the default changes.
:::

### Hard Fork 2

`hard_fork_2` targets mainnet as it will be after hard fork 2:

```toml
[compiler]
entrypoint = "puzzles"
hard_fork_2 = true
```

It allows the `modpow`, `keccak256` and [`sha256tree`](/docs/builtins.md#sha256tree) (**Unreleased**) builtins, which are errors without it, compiles `secp256k1_verify` and `secp256r1_verify` to their shorter opcodes, and runs and optimizes programs with the new cost model, in `rue test` and `rue debug` as well. Since the fork removes `LIMITS`, it also turns `operand_limits` off, unless you turn that on explicitly, which is an error. The `--hard-fork-2` flag turns it off even if `Rue.toml` turns it on.

This changes the compiled program, and so its puzzle hash, for programs that use the secp operators or `keccak256_verify`, and since the optimizer folds constants and compares costs for the target, it can change the output of other programs too. A program compiled with it can fail on mainnet until hard fork 2 activates. Before then, use [`keccak256_verify`](/docs/builtins.md#keccak256_verify) to check a Keccak-256 hash.

:::info[Unreleased]
Rue 0.13.1 doesn't have `sha256tree`. In that version, `--hard-fork-2` is also an error in a project that sets `operand_limits = true`, rather than turning it off.
:::

## Entrypoints

The `main` function in `main.rue` is the project's primary entrypoint, and is what `rue build` compiles by default.

Each file can also have its own `main` function, which can be compiled by passing the file to the CLI:

```bash
rue build puzzles/other.rue
```

And any exported function can be compiled with `--export`:

```bash
rue build --export my_puzzle
```

See [Functions](/docs/functions.md#entrypoints) for more on how entrypoints are compiled.

## Building Everything

When a project contains multiple puzzles, you can compile all of them at once:

```bash
rue build --all
```

This compiles the `main` function of every file, as well as every exported function in `main.rue`, and writes each one as a hex file. Add `--hash` to also write the tree hash of each program.

By default, the files are written next to their source file, and exports are prefixed with the name of the file they're in (such as `puzzles/main.rue.hex` and `puzzles/main.rue_my_puzzle.rue.hex`). If `dist_dir` is set in `Rue.toml`, they are all written to that directory instead, and are named after just the file or export (such as `dist/main.rue.hex` and `dist/my_puzzle.rue.hex`). Since those names can collide, two programs with the same name are an error.

## Deploying Puzzles

On the blockchain, a puzzle is identified by its puzzle hash, which is the tree hash of the compiled program. A different version of the compiler can compile the same code to a different program, for example because it optimizes it better. That gives it a different puzzle hash, and coins that are already locked with the old hash can only be spent with the old program. So once a puzzle is deployed, you need to keep the exact program it was compiled to:

- **Pin the compiler version.** Keep the `version` that `rue init` writes to `Rue.toml`. `rue build` and `rue test` fail with "Project version mismatch" if the CLI has a different version, so the project can't be rebuilt with another compiler by accident. You can install the matching one with `cargo install rue-cli --version <version> --locked`.
- **Commit the compiled output.** `rue build --all --hash` writes the hex and the tree hash of each program to files. Commit them, and load the hex in your application instead of compiling the puzzle again. You can also rebuild them in CI, and check that they haven't changed.
- **Compile for release**, without `--debug`. See [Debug Mode](/docs/debugging.md#debug-mode).

See [Security](/docs/security.md) for what to check before you deploy a puzzle.
