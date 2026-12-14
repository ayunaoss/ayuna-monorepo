# Go concurrency guard

This asset enforces the Go concurrency rules in
`references/golang_project.md`:

- non-test Go code must not use a bare `go` statement anywhere on a line
  (also after `{`, `;` or a label); use `conc.WaitGroup` or `conc/pool`. A single start/stop lifecycle goroutine may opt out with
  `//go:allow-bare-go: <reason>` on its own comment line directly above (not
  inside a `/* */` block or a raw string; at the end of a code line, Go
  rejects it as a misplaced compiler directive).
  The directive covers only that statement;
- no Go code, including `_test.go`, may use `sync.WaitGroup` or `errgroup`,
  whatever name, dot import or raw-string import they are imported under (other packages and
  variables with those names are not flagged);
- generated files (a `// Code generated ... DO NOT EDIT.` header) are skipped,
  and listed when outside `bufgen/`, so a hand-added header shows; so are `vendor`, `testdata` and folders
  starting with `_` or `.`, as Go ignores them; comments and string contents
  never count as code.

Run it from the target repository root (`$MR` is this skill's folder, see
SKILL.md). It needs only Python 3.8+:

```sh
python3 $MR/assets/tools/go_guard/guard.py --root .
```

Pass other scan roots for another layout:

```sh
python3 $MR/assets/tools/go_guard/guard.py --root . --roots services,pkg
```

The guard is a line-based scanner, not a type checker, so code review still
applies. Known limit: a qualified name split across lines (`sync.` on one
line, `WaitGroup` on the next) is not seen; gofmt never writes code that way.

Run the guard's own tests with `pytest $MR/assets/tools/go_guard` (in the
Ayuna monorepo: `uv run --group test pytest $MR/assets/tools/go_guard`). The
monorepo CI (`.github/workflows/ci.yml`) runs both the guard and its tests.

The default scan roots are the Ayuna monorepo layout (`apps`, `libs`, `bufgen`).
Override them with `--roots` for another layout.
