"""Go concurrency guard for Ayuna projects.

Rules (see ``references/golang_project.md`` in this skill):

* non-test Go code must not start a bare ``go`` statement; use conc.WaitGroup
  or conc/pool. A single start/stop lifecycle goroutine may opt out with a
  ``//go:allow-bare-go: <reason>`` comment on the line directly above (a ``//go:``
  comment at the end of a code line is a misplaced compiler directive and does not build).
* no Go code (including tests) may use ``sync.WaitGroup`` or ``errgroup``;
  use the conc equivalents.
* generated files are skipped.

Run it from the target repository root, or pass ``--root``. The default scan
roots are the Ayuna monorepo layout; pass ``--roots`` for another layout.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOTS = ("apps", "libs", "bufgen")
SKIP_DIRS = {"node_modules", ".venv", "vendor", "testdata"}

# `go` is a reserved word, so any `go` token left in code (comments and strings removed) starts a
# go statement, wherever it sits on the line: after `{`, `;`, a label or a case clause.
BARE_GO = re.compile(r"(?<![\w.])go\b")
SYNC_PATH = "sync"
ERRGROUP_PATH = "golang.org/x/sync/errgroup"
# An import path is an interpreted ("...") or raw (`...`) string literal.
IMPORT_SPEC = re.compile(r'(?:([A-Za-z_]\w*|\.)\s+)?(?:"([^"]+)"|`([^`]+)`)')
ALLOW_BARE_GO = "//go:allow-bare-go"
# The directive needs a reason: some text after the optional colon.
# The directive must open its comment line and carry a reason: "//go:allow-bare-go: <reason>"
# or "//go:allow-bare-go <reason>".
ALLOW_WITH_REASON = re.compile(r"//go:allow-bare-go(?:\s*:\s*|\s+)[^\s:]")
# Go's rule for generated files: a line matching this, before the package clause.
GENERATED = re.compile(r"^// Code generated .* DO NOT EDIT\.$")

BARE_GO_MESSAGE = (
    "bare go statement: use conc.WaitGroup or conc/pool; add "
    "'//go:allow-bare-go: <reason>' on the line above only for a single "
    "start/stop lifecycle goroutine"
)
WAITGROUP_MESSAGE = "sync.WaitGroup: use conc.WaitGroup"
ERRGROUP_MESSAGE = "errgroup: use conc/pool with errors"
SAME_LINE_MESSAGE = (
    "//go:allow-bare-go at the end of a code line does not compile (misplaced compiler "
    "directive); put it on its own line directly above the go statement"
)


@dataclass(frozen=True)
class Problem:
    path: Path
    line: int
    message: str


def _code(line: str, state: str) -> tuple[str, str, str]:
    """Return one line's code with comments and string contents removed, the carry-over state and
    the line's trailing `//` comment ("" if none).

    ``state`` is "" (code), "block" (inside /* */) or "raw" (inside a `raw string`). Strings are
    blanked so that text such as "/*" or "go func()" inside them is neither code nor a comment."""
    out: list[str] = []
    i, n = 0, len(line)
    while i < n:
        if state == "block":
            end = line.find("*/", i)
            if end == -1:
                return "".join(out), "block", ""
            i, state = end + 2, ""
            out.append(" ")
            continue
        if state == "raw":
            end = line.find("`", i)
            if end == -1:
                return "".join(out), "raw", ""
            i, state = end + 1, ""
            out.append('""')
            continue
        if line.startswith("//", i):
            return "".join(out), state, line[i:]
        if line.startswith("/*", i):
            i, state = i + 2, "block"
            continue
        ch = line[i]
        if ch == "`":
            i, state = i + 1, "raw"
            continue
        if ch in "\"'":
            i += 1
            while i < n and line[i] != ch:
                i += 2 if line[i] == "\\" else 1
            i += 1
            out.append('""')
            continue
        out.append(ch)
        i += 1
    return "".join(out), state, ""


def _is_generated(text: str) -> bool:
    for line in text.splitlines():
        if GENERATED.match(line):
            return True
        if line.startswith("package "):
            return False
    return False


def _imports(lines: list[str]) -> dict[str, set[str]]:
    """Map each import path to the names it is used under in this file ("." for a dot import)."""
    names: dict[str, set[str]] = {}
    in_block = False
    for line in lines:
        # Import paths never contain "//", so this safely drops a trailing comment.
        specs = line.split("//", 1)[0].strip()
        if in_block:
            if specs.startswith(")"):
                in_block = False
                continue
        elif specs.startswith("import"):
            specs = specs[len("import") :].strip()
            if specs.startswith("("):
                in_block = ")" not in specs
        else:
            continue
        for alias, quoted, raw in IMPORT_SPEC.findall(specs):
            path = quoted or raw
            names.setdefault(path, set()).add(alias or path.rsplit("/", 1)[-1])
    return names


def _qualified(
    names: set[str], members: str, dot_members: str
) -> re.Pattern[str] | None:
    """Match `<name>.<member>` for any import name, or a bare `dot_members` after a dot import;
    None when the package is not imported."""
    qualified = sorted(names - {".", "_"})
    parts = []
    if qualified:
        parts.append(
            rf"(?:{'|'.join(re.escape(n) for n in qualified)})\.(?:{members})\b"
        )
    if "." in names:
        parts.append(rf"(?:{dot_members})\b")
    return re.compile(rf"(?<![\w.])(?:{'|'.join(parts)})") if parts else None


def scan_file(path: Path, skipped: list[Path] | None = None) -> list[Problem]:
    text = path.read_text(encoding="utf-8")
    if _is_generated(text):
        if skipped is not None:
            skipped.append(path)
        return []

    imports = _imports(text.splitlines())
    # Only the names these packages are imported under count, so another package named
    # sync, or a variable named errgroup, is not mistaken for them.
    waitgroup = _qualified(imports.get(SYNC_PATH, set()), "WaitGroup", "WaitGroup")
    errgroup = _qualified(
        imports.get(ERRGROUP_PATH, set()), r"[A-Za-z_]\w*", "Group|WithContext"
    )

    is_test = path.name.endswith("_test.go")
    problems: list[Problem] = []
    state = ""
    # Whether the previous line is a comment line of its own that holds the directive
    # (not text inside a /* */ block or a raw string, and not after code).
    directive_above = False

    for number, line in enumerate(text.splitlines(), start=1):
        started_in_code = state == ""
        code, state, comment = _code(line, state)
        statements = len(BARE_GO.findall(code)) if not is_test else 0
        if statements:
            # The directive covers one statement only. Go rejects it at the end of a
            # code line.
            allowed = statements == 1 and directive_above
            if ALLOW_BARE_GO in comment:
                problems.append(Problem(path, number, SAME_LINE_MESSAGE))
            elif not allowed:
                problems.append(Problem(path, number, BARE_GO_MESSAGE))
        if waitgroup and waitgroup.search(code):
            problems.append(Problem(path, number, WAITGROUP_MESSAGE))
        if errgroup and errgroup.search(code):
            problems.append(Problem(path, number, ERRGROUP_MESSAGE))
        # Go accepts a //go: directive only at the start of a line, so not after `/* */`.
        directive_above = bool(
            started_in_code
            and line.lstrip().startswith("//")
            and ALLOW_WITH_REASON.match(comment.strip())
        )

    return problems


def scan_root(
    root: Path, roots: tuple[str, ...] = ROOTS, skipped: list[Path] | None = None
) -> list[Problem]:
    """Scan the Go files under ``roots``; generated files are appended to ``skipped``."""
    problems: list[Problem] = []
    for name in roots:
        base = root / name
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.go")):
            # Only folders below the scan root count, so a checkout that itself lives
            # under a folder named vendor or node_modules is still scanned.
            # Go itself ignores testdata and folders starting with "_" or ".".
            folders = path.relative_to(base).parts[:-1]
            if any(p in SKIP_DIRS or p.startswith(("_", ".")) for p in folders):
                continue
            problems.extend(scan_file(path, skipped))
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="repository root (defaults to the current directory)",
    )
    parser.add_argument(
        "--roots",
        default=",".join(ROOTS),
        help="comma-separated roots to scan (default: apps,libs,bufgen)",
    )
    args = parser.parse_args(argv)

    roots = tuple(root.strip() for root in args.roots.split(",") if root.strip())
    skipped: list[Path] = []
    problems = scan_root(args.root, roots, skipped)
    for problem in problems:
        try:
            shown = problem.path.relative_to(args.root)
        except ValueError:
            shown = problem.path
        print(f"{shown}:{problem.line}: {problem.message}")

    if problems:
        print(f"go guard: {len(problems)} violation(s)", file=sys.stderr)
        return 1

    # Any file can claim to be generated: list those outside bufgen/ (where generated code is
    # expected), so that a hand-added header shows in review and CI logs.
    for path in skipped:
        try:
            shown = path.relative_to(args.root)
        except ValueError:
            shown = path
        if shown.parts[:1] != ("bufgen",):
            print(f"{shown}: skipped as generated")
    print(
        f"go guard: ok ({len(skipped)} generated file(s) skipped)"
        if skipped
        else "go guard: ok"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
