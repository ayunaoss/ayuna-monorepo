---
name: ayuna-muster
description: >-
  Ayuna monorepo skill for Nx-based polyglot monorepos built with
  ayunaoss/ayuna-nxtools (@ayunaio/scaffold): scaffold Go, Python and TypeScript
  libraries and applications, shared types (bufgen or typegen), workspace sync,
  per-language checks, Containerfiles and licence files. Requires the ayuna-specmaker
  skills: every change goes through them. Use when the user wants to set up, extend
  or maintain such a monorepo, or asks how to scaffold, check or containerise a
  project inside one.
license: MIT
compatibility: Agent Skills (OpenCode, Claude Code, Codex, Antigravity). Linux, macOS or WSL2 with pnpm and Nx; Go, uv and Node.js per language used. Requires the seven ayuna-specmaker skills installed alongside (mandatory).
metadata:
  author: ayuna
  version: "0.1.0"
  repository: https://github.com/ayunaoss/ayuna-monorepo
  requires: ayuna-specmaker
  keywords: monorepo, nx, golang, python, typescript, applications, libraries
---

# Ayuna monorepo

Scaffolding and maintenance rules for Nx monorepos that mix Go, Python and
TypeScript. Run every command from the monorepo root unless stated otherwise.

## Requires the ayuna-specmaker skills (mandatory)

Every change here, from a new library to a dependency bump, runs through the
seven [ayuna-specmaker](https://github.com/ayunaoss/ayuna-specmaker) skills
(`specmaker`, `-ideate`, `-propose`, `-accredit`, `-scrum`, `-sprint`,
`-retro`), and the rest of this skill assumes them. **Before anything else:**

1. Load the `specmaker` skill (a plugin may list it as `specmaker:specmaker`),
   and run `doctor` as it shows (`SM` is the folder it locates). If it is
   missing, or `doctor` reports an install problem, **stop**: scaffold,
   generate and edit nothing.
2. Ask the user to install them. Only after a yes (it downloads code) run
   `npx skills add ayunaoss/ayuna-specmaker --skill '*' -a opencode -a claude-code`
   or `claude plugin marketplace add ayunaoss/ayuna-specmaker && claude plugin install specmaker@ayuna`,
   then run `doctor` again and continue only when its install check passes.

**Locate this skill** (your harness may not say where it lives):

```bash
R=$(git rev-parse --show-toplevel 2>/dev/null || pwd); for d in "${CLAUDE_SKILL_DIR}/../ayuna-muster" "$R/.opencode/skills/ayuna-muster" "$R/.agents/skills/ayuna-muster" "$R/.claude/skills/ayuna-muster" "$R/.agent/skills/ayuna-muster" "${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills/ayuna-muster" "$HOME/.agents/skills/ayuna-muster" "$HOME/.claude/skills/ayuna-muster" "$HOME/.gemini/config/skills/ayuna-muster" "$HOME/.gemini/antigravity/skills/ayuna-muster" "$HOME/.gemini/antigravity-cli/skills/ayuna-muster" "$HOME/.gemini/skills/ayuna-muster" "$HOME/.codex/skills/ayuna-muster"; do [ -f "$d/assets/tools/go_guard/guard.py" ] && { d=$(cd "$d" && pwd); case "$d" in "$R"/*) echo "${d#"$R"/}";; *) echo "$d";; esac; break; }; done
```

Call the printed folder `MR`. The language guides are in `$MR/references/` and
must be followed for every project in that language:

- `golang_project.md`
- `python_project.md`
- `typescript_project.md`

## Parameters: ask once, reuse everywhere

Before the first scaffold command, ask the user for these values, show them
back, and use only approved values. Reuse the same values for every project,
so the monorepo stays consistent.

| Placeholder | Meaning | Example |
|---|---|---|
| `<repo-namespace>` | Namespace shared by all projects | `acme` |
| `<monorepo-name>` | The repository's own name (kebab-case); no project may use it as `<project-name>`, as their package names would clash | `platform` |
| `<go-module-prefix>` | Go module path prefix shared by all Go projects | `github.com/acme/platform` |
| `<author-name>`, `<author-email>` | Package author metadata | `Alex Chen`, `alex@example.com` |
| `<license-type>` | SPDX identifier; `LicenseRef-Proprietary` (Python) and `UNLICENSED` (`package.json`) for proprietary code | `MIT`, `Apache-2.0` |
| `<project-name>` | One project's name (kebab-case) | `billing-api` |
| `<project-summary>` | One-line description; always quote it | `"Billing HTTP API"` |

## First use of the template

In a repository freshly created from the template (its root `package.json`
is still named `ayuna-monorepo`), do this once, before the first scaffold
command, with the user's approval:

1. **Name:** set `name` in `package.json` to
   `@<repo-namespace>/<monorepo-name>` and in `pyproject.toml` to
   `<repo-namespace>-<monorepo-name>`, then run `uv lock`.
2. **Licence:** copy the approved licence from `$MR/assets/license/` to
   `LICENSE` (see "Containerfiles and licences") and set the same identifier
   in `package.json` `"license"` and `pyproject.toml` `license`. For
   proprietary code there is no asset: ask the user for the notice text. The
   generators copy the root `LICENSE` into new projects only when it already
   exists.
3. **README:** replace the template's licence badge and its "Ayuna Monorepo
   License" section, which describe the template (Unlicense), with the
   repository's own; ask the user for the text.
4. Install: `pnpm install && pnpm nx sync`.

## Layout

- `bufgen/`: shared protobuf definitions and generated code (`bufgen/go`,
  `bufgen/py`, `bufgen/ts`).
- `apps/` and `libs/`: applications and libraries, grouped by language.
  The generators name them as follows (`<ns>` is `<repo-namespace>`,
  `<name>` is `<project-name>`):

| Language | Folder and Nx project | Package name |
|---|---|---|
| Go | `apps/go/<name>`, `libs/go/<name>`; Nx project `<name>` | module `<go-module-prefix>/apps/go/<name>` (or `libs/...`) |
| Python | `apps/py/<ns>-<name>`, `libs/py/<ns>-<name>`; Nx project `<ns>-<name>` | `<ns>-<name>` (use it for `uv --package`) |
| TypeScript | `apps/ts/<ns>-<name>`, `libs/ts/<ns>-<name>`; Nx project `<ns>-<name>` | `@<ns>/<name>` (use it for `pnpm --filter`) |

Root workspace files define project membership:

| Language | Workspace file | Check tooling |
|---|---|---|
| Go | `go.work` | `go vet`, golangci-lint |
| TypeScript | `pnpm-workspace.yaml` | `pnpm`, `biome` |
| Python | `pyproject.toml` `[tool.uv.workspace]` | `uv`, `ruff` |

**Keep workspace files in sync with the commands, never by hand.** All
three commands are idempotent.

- `projects-sync` only registers missing projects in the workspace files; the
  executor installs and builds nothing (pnpm may still refresh the lockfile
  before it runs nx).
- `workspace-sync` registers projects too, then prepares bufgen code
  generation (`buf dep update` when `bufgen/buf.lock` is missing, `buf
  generate` when bufgen has `.proto` files, `go mod tidy` in `bufgen/go`),
  then runs `go work sync`, `pnpm clean && pnpm install`, `uv sync --refresh
  --all-groups --all-packages` and `pnpm nx run-many -t build`. It reinstalls
  dependencies and builds every project, so treat it as a dependency install
  (ask first). Generation needs `buf` (the root `@bufbuild/buf`), the plugins
  in `bufgen/buf.gen.yaml` (`protoc-gen-openapi` on `PATH`) and network
  access to buf.build. If generation fails, the other steps still run;
  existing generated code is kept with a warning, otherwise the sync fails at
  the end.
- `workspace-purge` removes entries for deleted projects, then does the same
  bufgen, install and build steps.

```bash
pnpm nx workspace-sync && pnpm nx sync     # after adding or generating projects
pnpm nx projects-sync && pnpm nx sync      # register only (no install or build)
pnpm nx workspace-purge && pnpm nx sync    # after deleting projects
```

## Shared types: bufgen (recommended) or typegen

Use one of them for types shared across languages, not both. Prefer
**bufgen**.

```bash
# bufgen: creates bufgen/ with buf.yaml, buf.gen.yaml and a sample bufgen/<repo-namespace>/v1/greeting.proto
pnpm nx g @ayunaio/scaffold:bufgen --repoNamespace <repo-namespace> --authorName <author-name> --authorEmail <author-email> --license <license-type> --goModPrefix <go-module-prefix>
# edit or add .proto files under bufgen/<repo-namespace>/, then generate Go, Python and TypeScript code
pnpm nx workspace-sync && pnpm nx sync
# regenerate on purpose, or re-resolve buf dependencies (workspace-sync keeps an existing buf.lock)
pnpm nx run <repo-namespace>-bufgen:codegen
# regenerate from scratch when generated code is stale
pnpm nx run <repo-namespace>-bufgen:codepurge && pnpm nx run <repo-namespace>-bufgen:codegen
```

```bash
# typegen: creates the typegen project; model definitions go in typegen/src/main.tsp
pnpm nx g @ayunaio/scaffold:typegen --repoNamespace <repo-namespace> --authorName <author-name> --authorEmail <author-email> --license <license-type> --goModPrefix <go-module-prefix>
pnpm nx workspace-sync && pnpm nx sync
# generate and format libs/go/gotypes, libs/py/<repo-namespace>-pytypes and libs/ts/<repo-namespace>-tstypes
make -C typegen all
pnpm nx workspace-sync && pnpm nx sync
```

## Libraries and applications

Each generator registers the project in its language's workspace file. Run
the sync commands afterwards.

```bash
pnpm nx g @ayunaio/scaffold:go-lib --repoNamespace <repo-namespace> --name <project-name> --modulePrefix <go-module-prefix> --summary <project-summary>
pnpm nx g @ayunaio/scaffold:go-app --repoNamespace <repo-namespace> --name <project-name> --modulePrefix <go-module-prefix> --summary <project-summary>
pnpm nx g @ayunaio/scaffold:py-lib --repoNamespace <repo-namespace> --name <project-name> --authorName <author-name> --authorEmail <author-email> --license <license-type> --summary <project-summary>
pnpm nx g @ayunaio/scaffold:py-app --repoNamespace <repo-namespace> --name <project-name> --authorName <author-name> --authorEmail <author-email> --license <license-type> --summary <project-summary>
pnpm nx g @ayunaio/scaffold:ts-lib --repoNamespace <repo-namespace> --name <project-name> --authorName <author-name> --authorEmail <author-email> --license <license-type> --summary <project-summary>
pnpm nx g @ayunaio/scaffold:ts-app --repoNamespace <repo-namespace> --name <project-name> --authorName <author-name> --authorEmail <author-email> --license <license-type> --summary <project-summary>
```

### Finish each generated project

The generators write lint-clean code with `lint`, `test` and `build`
targets, so a generated project passes the CI `run-many` steps as it is. Python and
TypeScript projects also get a `typecheck` target and a sample test; Go
projects get neither (`go build` and `go vet` cover type checking). Before
the change is done:

1. **Tests:** replace the sample test with real tests (and add the first
   ones to Go projects) as the project gains code.
2. **Licence:** the generators write `<license-type>` (default `MIT`) into
   `package.json` and `pyproject.toml`, and copy the root `LICENSE` into
   `bufgen/py`, `bufgen/ts`, TypeScript libraries and Python projects when
   it exists and the licence matches the root `package.json` `license`
   (otherwise they warn and skip). By hand:
   - no root `LICENSE` at generation time (the template ships none on
     purpose): copy it into those projects once it exists;
   - a project licence different from the root one: add that project's
     `LICENSE`;
   - proprietary code: `--license UNLICENSED` suits `package.json`, but
     Python then gets no `license` line (only valid SPDX is written);
     `--license LicenseRef-Proprietary` suits Python, but `package.json`
     gets the same string. Fix the other side by hand.

### Depending on another project

Declare every dependency between workspace projects; the workspace files
alone are not enough for each project's own `build`.

- **Go:** in the importing module's `go.mod`, add a `require` for the
  dependency and a `replace` pointing at the dependency's module folder,
  relative to the importing module (the generated `go.mod` shows both,
  commented out, for bufgen), for example for `libs/go/core-lib` from `apps/go/billing-api`:

  ```text
  require github.com/acme/platform/libs/go/core-lib v0.0.0
  replace github.com/acme/platform/libs/go/core-lib => ../../../libs/go/core-lib
  ```

  Without them `go build` works through `go.work`, but the `build` target's
  `go mod tidy` looks the module up on the network and fails. The same
  applies to `bufgen/go` and `libs/go/gotypes`.
- **TypeScript:** `pnpm --filter <package-name> add "<dependency-package-name>@workspace:*"`,
  then `pnpm nx sync` to add the TypeScript project references.
- **Python:** `uv add --package <package-name> <dependency-package-name>`; it
  writes `{ workspace = true }` under `[tool.uv.sources]`.

## Configuration and deployment values

These rules apply to every language, and to templates, scripts and Compose files.

- **No deployment-specific values in source:** no service hostnames and ports,
  URLs, database or broker addresses, TLS and secret file paths, cloud
  endpoints or environment names. Examples of what not to write:
  `service-a:8080`, `http://auth-server:9000`,
  `/run/secrets/api-keys`.
- **Configuration, resolved once:** put each value in an environment variable
  or a configuration file. A local-development default is allowed only when
  it is safe and clearly local. Resolve values once at the boundary (process
  startup, config loader or template renderer) and pass them down. Never
  scatter `os.Getenv`, `process.env` or `os.environ` reads through business
  logic.
- **One name everywhere:** code, templates and deployment manifests use the
  same names, so one override updates all of them. Prefer a small, documented
  set of scalars (`SERVICE_A_URL`, `AUTH_SERVER_URL`, `TLS_CERT_FILE`), plus
  a structured config file for lists and maps.
- **Replaceable endpoints:** local defaults may match the checked-in Compose
  stack, but Kubernetes and production must be able to replace every endpoint
  without code changes. A default never points at a production host and never
  contains a real credential.
- **Fail fast:** validate required configuration at startup, failing with a
  message that names the missing key. Never silently fall back to a hardcoded
  address, and never log secret values.
- **Fixtures stay in tests:** tests and local verification harnesses may use
  fixed loopback fixtures; production code, reusable libraries, rendered
  configs and deployment scripts may not.
- **New dependencies are configured:** a new external dependency adds its
  endpoint to the configuration surface in the same change, with its variable
  documented and the local default and deployment example updated.

## Checks

- Use LSP diagnostics first (definitions, references, hover); use CLI checks
  when the LSP is unavailable or not enough.
- Scope checks to the changed files or their owning project. Avoid whole-repo
  runs unless asked.
- Exact commands are in the language guides. Repository scripts, Nx targets
  and CI take precedence.
- **Go concurrency guard:**
  `python3 $MR/assets/tools/go_guard/guard.py --root .` checks the
  goroutine rules in `golang_project.md` (every non-test `go` statement, and
  `sync.WaitGroup` and `errgroup` under any import name). It is a
  line-based scanner, not a type checker; review still applies. Its README
  covers options and tests.

## Containerfiles and licences

- **Containerfiles:** `$MR/assets/oci/go.Containerfile` (go-app),
  `py.Containerfile` (py-app), `node.Containerfile` (ts-app and other
  plain Node.js apps) and `nextjs.Containerfile` (Next.js apps with
  `output: "standalone"`; ts-app does not create these). Copy one to the app folder
  as `Containerfile` and build it **from the monorepo root**, so the root
  lockfiles, `go.work` and sibling workspace packages are in the build
  context; the root `.dockerignore` keeps local state out of it. The header
  of each file shows the build command and its arguments (`AYUNA_PROJECT`,
  `AYUNA_PROJECT_DIR`, `AYUNA_PACKAGE`); replace the `my-service` defaults
  or pass them as build arguments. `AYUNA_UID`, `AYUNA_GID` and
  `AYUNA_HOME` default to the `ayuna` user of the `ayuna-oci` images
  (10001:10001, `/opt/ayuna`); change them only for other base images. The
  Python image runs the `run-app` console script that `py-app` declares;
  the Node.js image runs `dist/index.js`, the `start` entry of `ts-app`; add
  `"files": ["dist"]` to the app's `package.json`, or `pnpm deploy` copies
  its sources and tests into the image too. The Go and Python files have a
  commented-out block for optional system packages; uncomment it only if
  the app needs them.
- **Licence files:** `$MR/assets/license/MIT`, `Apache-v2.0` and `EPL-v2.0`.
  Replace `<year-or-year-range>` and `<license-owner-or-group-name>` with
  approved values.
- **Monorepo licence:** the template ships no root `LICENSE` on purpose; its
  root manifests default to MIT. When the approved `<license-type>` is set and
  the root has no `LICENSE` (normally during "First use of the template"),
  copy the matching file from `$MR/assets/license/`
  to `LICENSE` and set the same SPDX identifier in `package.json` `"license"`
  and `pyproject.toml` `license` (proprietary: `"UNLICENSED"` and
  `"LicenseRef-Proprietary"`). Never change an existing `LICENSE` or licence
  field without the user's approval.

## With the specmaker workflow

Every change here follows the specmaker workflow (see the requirement above):

- **propose:** record the shared-types choice (bufgen or typegen) and any
  new language or framework as an ADR. List the workspace files that the
  sync commands will change in the File Boundary. With a system map
  (`specmaker/system.md`), each library or application a generator will
  create is an ADDED component in the change's `system.md`, and the
  workspace files are `shared` paths. Register `bufgen` as a library with
  each `.proto` under `Contracts` and `pnpm exec buf lint` and `pnpm exec buf
  breaking --against '../.git#branch=main,subdir=bufgen'` as its `Gates`
  (they run in `bufgen/`; leave out `buf breaking` until bufgen exists on
  `main`, as it fails when the base has no `.proto` files);
  every component importing its generated code depends on it.
- **project.md Quality Gates:** use the scoped check commands from the
  language guides (or the Nx targets), plus the Go guard when Go is used. With a
  system map, give each component its own check commands as `Gates` (they
  run in its folder) and keep whole-repo checks, such as the Go guard, in
  `project.md` named `<name> (always)` so they run in every sprint.
- **sprint:** scaffold with the generators above; never hand-write what a
  generator produces.
