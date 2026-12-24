#!/usr/bin/env python3
"""Compile, test and format check the Rue examples in the docs.

Every ```rue block in docs/ is written to its own file and checked with the `rue` CLI:

- It must compile without errors or warnings. Unused items are allowed, since most examples only
  declare the items they show. If it has a `main` function, `rue build` must succeed as well.
- Any `test fn` in it must pass.
- It must already be formatted the way `rue fmt` formats it.

The info string after ```rue changes what's checked:

- ```rue ignore  Skip the block, such as a fragment that continues an earlier block, a file of a
                 multi-file example, or a definition that's only there to be read.
- ```rue error   The block deliberately shows an error, so it must fail to compile.
- ```rue warn    The block deliberately shows a warning, so warnings are allowed.
- ```rue nofmt   Don't check the formatting. Only use this where `rue fmt`'s output is clearly worse
                 to read, and say why in a comment next to the block.
- ```rue hard_fork_2
                 Compile and test the block with `--hard-fork-2`, for code that uses builtins that
                 are only available after hard fork 2, such as `modpow` and `keccak256`.
- ```rue unreleased
                 The block uses something that isn't in a Rue release yet.

The docs describe the latest Rue release, whose version is in `.rue-version`, along with what's been
merged since, up to the commit in `.rue-unreleased`. So the examples are checked twice:

- With the release, every block must pass except the `unreleased` ones, which must fail to compile
  (or name an unknown lint). If one compiles, it doesn't need to be marked (or the feature has been released since).
- With `--unreleased`, and a CLI built from the commit in `.rue-unreleased`, every block must pass.

Usage:
  scripts/check-rue-examples.py [PAGE.md ...] [--rue PATH] [--unreleased]

  PAGE.md       Only check these pages (default: every page in docs/).
  --rue PATH    The `rue` binary to use (default: `rue` on PATH).
  --unreleased  The binary is built from the commit in `.rue-unreleased`, rather than a release.
"""

import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
VERSION_FILE = ROOT / ".rue-version"
UNRELEASED_FILE = ROOT / ".rue-unreleased"
FENCE = re.compile(r"^(\s*)```rue\b(.*)$")
MODES = {"ignore", "error", "warn", "nofmt", "hard_fork_2", "unreleased"}
JOBS = 4


def parse_args(argv):
    pages, rue, unreleased = [], "rue", False
    i = 0
    while i < len(argv):
        if argv[i] == "--rue":
            rue = str(Path(argv[i + 1]).resolve())
            i += 2
        elif argv[i] == "--unreleased":
            unreleased = True
            i += 1
        elif argv[i] in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        else:
            pages.append(Path(argv[i]).resolve())
            i += 1
    return pages or sorted(DOCS.rglob("*.md")), rue, unreleased


def extract(page):
    """Yields (line number, modes, code) for every rue block in a page."""
    lines = page.read_text().split("\n")
    i = 0
    while i < len(lines):
        match = FENCE.match(lines[i])
        i += 1
        if not match:
            continue
        indent, info = match.groups()
        start, body = i, []
        while i < len(lines) and not lines[i].strip().startswith("```"):
            line = lines[i]
            body.append(line[len(indent) :] if line.startswith(indent) else line)
            i += 1
        i += 1
        yield start, set(info.split()), "\n".join(body) + "\n"


def run(rue, args, cwd):
    result = subprocess.run([rue, *args], cwd=cwd, capture_output=True, text=True)
    return result.returncode, (result.stdout + result.stderr).strip()


def diagnostics(output, prefix):
    return [line for line in output.splitlines() if line.startswith(prefix)]


def cli_version(rue):
    """The version of the CLI, which `rue init` writes to the manifest it creates."""
    with tempfile.TemporaryDirectory() as tmp:
        code, output = run(rue, ["init", "project"], tmp)
        if code != 0:
            sys.exit(f"`{rue} init` failed:\n{output}")
        manifest = (Path(tmp) / "project" / "Rue.toml").read_text()
        match = re.search(r'^version\s*=\s*"([^"]+)"', manifest, re.M)
        if not match:
            sys.exit(f"Couldn't find the version in the manifest that `{rue} init` created")
        return match.group(1)


def check(rue, unreleased, modes, code, tmp):
    """Returns the problems with a block, if any."""
    unknown = modes - MODES
    if unknown:
        return [f"Unknown info string {', '.join(sorted(unknown))} (expected one of {', '.join(sorted(MODES))})"]

    file = Path(tmp) / "main.rue"
    file.write_text(code)

    flags = ["-A", "unused", *(["--hard-fork-2"] if "hard_fork_2" in modes else [])]

    status, output = run(rue, ["test", *flags, "main.rue"], tmp)
    errors = diagnostics(output, "Error")
    warnings = diagnostics(output, "Warning")

    if "unreleased" in modes and not unreleased:
        # A lint that's too new is a warning rather than an error
        unsupported = errors or "Warning[unknown_lint]" in output
        return [] if unsupported else ["Marked `unreleased`, but it compiles with the released version"]

    if "error" in modes:
        return [] if errors else ["Expected the block to fail to compile, but it compiled"]

    problems = []
    if errors or status != 0:
        problems.append(output or f"`rue test` exited with status {status}")
    elif warnings and "warn" not in modes:
        problems.extend(warnings)

    if not problems and re.search(r"\bfn\s+main\b", code):
        status, output = run(rue, ["build", *flags, "main.rue"], tmp)
        if status != 0:
            problems.append(f"`rue build` failed:\n{output}")

    if "nofmt" in modes:
        return problems

    status, output = run(rue, ["fmt", "--check", "main.rue"], tmp)
    if status != 0:
        run(rue, ["fmt", "main.rue"], tmp)
        problems.append(f"Not formatted. `rue fmt` formats it as:\n{file.read_text()}")

    return problems


def main():
    pages, rue, unreleased = parse_args(sys.argv[1:])

    expected = VERSION_FILE.read_text().strip()
    actual = cli_version(rue)
    # A CLI built from a commit has the version of the last release, or of the next one if it's
    # already been bumped, so only a released one can be checked
    if not unreleased and actual != expected:
        sys.exit(
            f"The docs are written against Rue {expected} (see .rue-version), but `{rue}` is {actual}. "
            "Install the right version with `cargo install rue-cli --version "
            f"{expected}`, or pass a different binary with --rue."
        )

    name = f"commit {UNRELEASED_FILE.read_text().strip()[:8]}" if unreleased else actual

    blocks = [
        (page.relative_to(ROOT), line, modes, code)
        for page in pages
        for line, modes, code in extract(page)
        if "ignore" not in modes
    ]

    def check_block(block):
        _, _, modes, code = block
        with tempfile.TemporaryDirectory() as tmp:
            return check(rue, unreleased, modes, code, tmp)

    failed = 0
    with ThreadPoolExecutor(JOBS) as pool:
        for (page, line, _, _), problems in zip(blocks, pool.map(check_block, blocks)):
            if problems:
                failed += 1
                print(f"{page}:{line}")
                for problem in problems:
                    print("    " + problem.replace("\n", "\n    "))

    print(f"Checked {len(blocks)} examples against Rue {name}: {len(blocks) - failed} passed, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
