# TypeScript Project

* Follow runtime, package manager, test, lint, and type-check commands defined by repository first. Detect them from `package.json`, lockfiles, runtime files, and CI.
* For an unconfigured project, use active Node.js LTS version 24 or later and `pnpm`. Verify with `node --version` and `pnpm --version`.
* Install pnpm only when approved, at the version `packageManager` in `package.json` pins: `npm install -g pnpm@<version>`.
* For a new repository (not a project inside this workspace), set `packageManager` to pnpm in its root `package.json`.
* Run `pnpm install` from the monorepo root when dependency installation is required.
* Use `jest` for testing, `biome` for formatting and linting. Install on approval as dev dependencies using pnpm.
* Root-level `pnpm-workspace.yaml` lists the TypeScript projects. A new project missing there needs `pnpm nx projects-sync && pnpm nx sync` (or `pnpm nx workspace-sync` when dependencies must also be installed; ask first).
* Fix lint and type-checking errors. Fix warnings where possible. Suppress a warning only with a specific, documented reason.

## Checking and Debugging

* Prefer local LSP (tsserver) diagnostics first; confirm with the CLI.
* Run from the repo root, scoped to changed files:
  * `pnpm --filter <package-name> --fail-if-no-match exec biome check src` (add `--write` to apply safe fixes). Each project has its own root `biome.json`, so run biome per project, not on files from the repo root.
  * `pnpm nx run <nx-project>:typecheck` for type-checking the owning project, and `pnpm nx run <nx-project>:test` for its tests. These build workspace dependencies first; the plain pnpm equivalents (`pnpm --filter <package-name> --fail-if-no-match exec tsc --noEmit`, `... test`) fail with "Cannot find module" until those are built (`pnpm --filter '<package-name>^...' run build`).
  * `pnpm --filter <package-name> --fail-if-no-match exec jest <path>` for one test file (jest is a project dependency, not a root one).
  * `<package-name>` is `name` in the project's `package.json` (`@<repo-namespace>/<project-name>` for generated projects), not the Nx project name. Without `--fail-if-no-match`, a filter that matches nothing exits 0 and looks like a pass.
* Run `pnpm install` only when dependencies changed and with approval.

## Code Formatting

* For nested functions and control blocks like `if`, `for`, and `while` within the function body, prefer the following formatting style:
  * Ensure newline after the block if the block is not ending the function.
  * Ensure newline before the block if it is not the first statement in the function body.

## Recommended Packages

These are the project's first-choice packages, not optional suggestions. When a need matches one, use it; do not add a parallel library or hand-roll an equivalent. Adding or replacing a package requires updating the approved dependency list and the licence inventory.

* **[jest](https://github.com/jestjs/jest)**: For testing TypeScript code.
* **[biome](https://github.com/biomejs/biome)**: For code formatting and linting TypeScript code.
* **[typescript](https://www.typescriptlang.org/)**: For type-checking TypeScript code.
* **[ts-node](https://typestrong.org/ts-node/)**: For running TypeScript code directly.
* **[swc/jest](https://github.com/swc-project/swc)**: For using SWC as a fast TypeScript compiler with Jest.
* **[yaml](https://github.com/eemeli/yaml)**: For parsing and stringifying YAML in TypeScript projects.
* **[toml](https://github.com/sunnyadn/js-toml)**: For parsing and stringifying TOML in TypeScript projects.
* **[connect-es](https://github.com/connectrpc/connect-es)**: For building Connect RPC clients and servers in TypeScript.
