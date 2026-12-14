# Ayuna Monorepo

[![Unlicense](https://img.shields.io/badge/license-Unlicense-blue.svg?style=flat-square)](#ayuna-monorepo-license)

> The template repository to create monorepo project for golang, python, and typescript managed by **[nx](https://nx.dev)**.
> It uses **[@ayunaio/scaffold](https://www.npmjs.com/package/@ayunaio/scaffold)** Nx plugin for scaffolding and workspace management.
>
> Refer to [**AyunaIO Scaffold**](https://github.com/ayunaoss/ayuna-nxtools/blob/main/tools/scaffold/README.md) for detailed instructions on initializing the project structure, generating code, and managing workspace entries.

---

## Ayuna Monorepo License

The `ayuna-monorepo` template project itself is released under the **Unlicense** (*license text below*).
It deliberately ships no root `LICENSE` file, so a derived monorepo does not inherit one by accident.

The root manifests declare **MIT** as the default for derived monorepos (`"license": "MIT"` in `package.json`, `license = "MIT"` in `pyproject.toml`).
Change it during [Initial Setup](#initial-setup).

```md
This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or
distribute this software, either in source code form or as a compiled
binary, for any purpose, commercial or non-commercial, and by any
means.

In jurisdictions that recognize copyright laws, the author or authors
of this software dedicate any and all copyright interest in the
software to the public domain. We make this dedication for the benefit
of the public at large and to the detriment of our heirs and
successors. We intend this dedication to be an overt act of
relinquishment in perpetuity of all present and future rights to this
software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR
OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.

For more information, please refer to <https://unlicense.org>
```

---

## Prerequisites

| Tool | Version | Needed for |
|---|---|---|
| Node.js | 24 or later | Nx and TypeScript projects |
| pnpm | as pinned in `packageManager` of `package.json` (install that version, for example with `npm install -g pnpm@<version>`) | workspace and TypeScript projects |
| uv, Python | uv, Python 3.12 or 3.13 | Python projects and the Go guard tests |
| Go, golangci-lint | Go 1.27 or later, golangci-lint v2 | Go projects |

Install only the languages you use. To pin the versions per checkout, use a tool such as [direnv](https://direnv.net) (`.envrc` is git-ignored, so each developer keeps their own), mise or asdf.

---

## Initial Setup

Before generating any project, ensure to update the monorepo project name in the base configuration files.
For example, if you choose the namespace as `acmecorp` and the name as `my-examples`,

* Replace `ayuna-monorepo` with `@acmecorp/my-examples` in the `name` of `package.json` in the monorepo root.
* Replace `ayuna-monorepo` with `acmecorp-my-examples` in the `name` of `pyproject.toml` in the monorepo root, then run `uv lock` to update `uv.lock`.
* Choose the license of your monorepo (default: MIT):
  * Copy a license text to `LICENSE` in the monorepo root, for example `cp .agents/skills/ayuna-muster/assets/license/MIT LICENSE` (also available: `Apache-v2.0`, `EPL-v2.0`), and replace `<year-or-year-range>` and `<license-owner-or-group-name>` in it.
  * Set the same [SPDX identifier](https://spdx.org/licenses/) (e.g. `MIT`, `Apache-2.0`, `EPL-2.0`) in `"license"` of `package.json` and `license` of `pyproject.toml`. For a proprietary monorepo, use `"UNLICENSED"` in `package.json` and `license = "LicenseRef-Proprietary"` in `pyproject.toml`.
  * Optionally add `license-files = ["LICENSE"]` to `pyproject.toml` once the `LICENSE` file exists.
  * Replace the license badge and the [Ayuna Monorepo License](#ayuna-monorepo-license) section of this README with your own.
  * Pass your licence to the generators with `--license <SPDX-id>` (`MIT` when left out, except `bufgen`, which requires it; Go projects have no licence option). They copy the root `LICENSE` into Python projects, TypeScript libraries and `bufgen` when it exists and matches the root `package.json` licence; projects generated before the root `LICENSE` existed need a copy by hand (the `ayuna-muster` skill takes care of this).
* Run `pnpm install`, then `pnpm nx sync` to synchronize the TypeScript project references.

> **IMPORTANT**:
>
> * Do not delete the configuration files in the monorepo root. They are needed for proper workspace management and synchronization.
> * Ensure to update this *README* file with appropriate documentation for your monorepo project.

---

## Agent skills

The `.agents/skills/ayuna-muster` skill gives coding agents the scaffolding commands, per-language rules, Containerfiles and licence files for this monorepo.
It ships with the template, so every monorepo created from it has the skill too.

### Where agents find it

| Agent | Location |
|---|---|
| Agents that read `.agents/skills` (for example OpenCode and Codex) | `.agents/skills/ayuna-muster` |
| Claude Code | `.claude/skills/ayuna-muster`, a symlink to the folder above (on Windows, enable `core.symlinks` in git, or copy the folder instead) |

### Prerequisite: the ayuna-specmaker skills

The skill requires the seven **[ayuna-specmaker](https://github.com/ayunaoss/ayuna-specmaker)** skills, which run every change as a spec-driven workflow.
Install them once, from the monorepo root:

```bash
npx skills add ayunaoss/ayuna-specmaker --skill '*' -a opencode -a claude-code
```

In Claude Code you can install them as a plugin instead:

```bash
claude plugin marketplace add ayunaoss/ayuna-specmaker && claude plugin install specmaker@ayuna
```

If they are missing, the agent stops before changing anything and asks you to install them.

### Using the skill

Start your coding agent in the monorepo root and describe what you want; the agent loads the skill when the request matches.
In Claude Code you can also load it explicitly with `/ayuna-muster`.

On first use the agent:

1. Checks that the ayuna-specmaker skills are installed (their `doctor` check).
2. Asks you once for the values it reuses for every project, and shows them back for approval:
   repository namespace, Go module prefix, author name and email, license type, and for each project its name and one-line summary.
3. Runs the change through the specmaker workflow (ideate, propose, sprint and so on), using the `@ayunaio/scaffold` generators instead of hand-writing what they produce, then runs `pnpm nx workspace-sync && pnpm nx sync` (which also generates bufgen code, installs dependencies and builds every project).
4. Finishes each generated project: passes your licence to the generators, copies `LICENSE` files the generators could not, and replaces sample tests with real ones as code is added.

Example requests:

* *"Set up shared types with bufgen for Go, Python and TypeScript."*
* *"Add a Go application `billing-api` and a Python library `billing-models`."*
* *"Add a Containerfile for the `billing-api` app."*
* *"Add an Apache-2.0 LICENSE to this monorepo."*
* *"Check my changes in `libs/py/billing-models`."*

What it covers:

| Area | Details |
|---|---|
| Scaffolding | Go, Python and TypeScript libraries and applications; shared types with bufgen (recommended) or typegen |
| Workspace | Keeping `go.work`, `pnpm-workspace.yaml` and `pyproject.toml` members in sync through the Nx commands |
| Coding rules | Per-language guides in `.agents/skills/ayuna-muster/references/` (versions, lint and type checks, recommended packages, Go concurrency rules) |
| Checks | Scoped lint, type and test commands; the Go concurrency guard (`assets/tools/go_guard`), which CI also runs |
| Containers and licences | Containerfiles for Go, Python, Node.js and Next.js apps, built from the monorepo root (see the header of each file; `.dockerignore` keeps local state out of the build context); MIT, Apache-2.0 and EPL-2.0 licence texts |

The skill is part of your repository once you create a monorepo from this template: adapt its rules and references to your project as needed.
