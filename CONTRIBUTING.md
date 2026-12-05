# Contributing to UnitDeck

**English** | [Italiano](CONTRIBUTING.it.md)

Thank you for considering a contribution. This document describes how the repository is organised and how changes get in.

## Branches

| Branch | Purpose |
|--------|---------|
| `main` | Always matches the latest release. Only release PRs from `develop` and `hotfix/*` branches land here. |
| `develop` | Ongoing development, default branch, target of all feature and fix PRs. |
| `feature/*`, `fix/*` | Created from `develop`, merged back into `develop` with a **squash** merge. |
| `hotfix/*` | Urgent fixes created from `main`, merged into `main` with a merge commit and then brought back into `develop`. |

## Development setup

```bash
git clone https://github.com/n1c0p/UnitDeck.git
cd UnitDeck
python3 -m venv .venv
.venv/bin/pip install -e ".[dev,gui,tui]"
.venv/bin/python -m unitdeck        # or: .venv/bin/unitdeck-tui
```

Before every commit run the same checks as the CI:

```bash
.venv/bin/ruff check . && .venv/bin/ruff format --check .
.venv/bin/reuse lint
.venv/bin/pytest
```

Writing **system** unit files goes through the privileged helper, which pkexec only runs from its installed path. To try it from a checkout, install the helper and its polkit policy once (and remove them with `uninstall`):

```bash
packaging/install-dev-helper.sh
```

While developing, never touch real system services: use throwaway **user** units named `test-unitdeck-*.service` and remove them when you are done.

## Pull request flow

1. Start from an up-to-date `develop` in a `feature/<topic>` or `fix/<topic>` branch.
2. Use [Conventional Commits](https://www.conventionalcommits.org/) messages: `feat:`, `fix:`, `docs:`, `chore:`, `ci:`, `refactor:`, `test:`.
3. Every source file (Python, scripts, workflows, `.policy`, `.desktop`, templates) starts with the SPDX header:

   ```python
   # SPDX-License-Identifier: GPL-3.0-or-later
   # SPDX-FileCopyrightText: 2026 Nicola Palmieri (n1c0p)
   ```

   Files that cannot carry a header are listed in `REUSE.toml`. `reuse lint` must pass.
4. Add an entry to the **Unreleased** section of `CHANGELOG.md` **and** `CHANGELOG.it.md` for every completed feature or fix.
5. Do not commit personal or network data: no IP addresses, usernames, hostnames or local paths, not even in tests or examples.
6. Open the PR against `develop`. The `ci` check (ruff, `reuse lint`, pytest) must pass on every PR, documentation-only ones included: a required check that never reports would block the merge. PRs are squash-merged.

## Architecture in one paragraph

`unitdeck.backend` is plain Python: `base.py` (units, action rules, the `Signal` observer and the `Runtime`/`Transport` protocols), `systemd.py` (the D-Bus logic), `unitfiles.py`, `journal.py`, `linger.py`. A *runtime* supplies buses, a timer and subprocesses: `qt_runtime.py` for the desktop application (QtDBus, QTimer, QProcess) and `asyncio_runtime.py` for the terminal interface (dbus-fast, asyncio). Toolkit code lives only under `unitdeck.gui` (Qt) and `unitdeck.tui` (Textual); shared labels and error reasons are in `unitdeck.messages`. Tests drive the backend through the fake transport and runtime in `tests/fake_transport.py`.

## Adding a service template

Templates live in `src/unitdeck/templates/` as `NN-name.service` files (the number sets the order in the wizard). Each starts with the SPDX header and one line `# unitdeck: name=<label shown in the wizard>; scope=user|system|both`. The body is a normal unit file with `{PLACEHOLDERS}`. Both interfaces leave a placeholder that fills a whole line, `Key={PLACEHOLDER}`, to the service editor: the line is dropped when empty (`DESCRIPTION`, `TYPE` and `WANTED_BY` get a default value); only a placeholder used inside a value, like `ExecStart=/usr/bin/gio mount smb://{SERVER}/{SHARE}`, becomes a field asked before the editor (`Template.fields`). Add the label of a new placeholder to `LABELS` in `src/unitdeck/newservice.py` and to the Italian catalogue. Other comment lines are kept in the generated unit, so use them to explain what the user must prepare.

The directives the service editor offers, with their description, example and value type, are in `src/unitdeck/backend/directives.py`; a new one also needs the Italian translation of its description in `i18n.py`. The editor itself is drawn twice, `gui/service_form.py` (Qt) and `tui/service_editor.py` (Textual), on shared code: `backend/unitparse.py` keeps the text and the form in sync, `newservice.py` prefills a new service.

## Bilingual documentation

`README`, `CHANGELOG` and `CONTRIBUTING` exist in English (`*.md`, the reference version) and Italian (`*.it.md`), each with a language switcher at the top. Any change to one language must be mirrored in the other **in the same commit**. Interface strings are written in English in the code, wrapped in `tr()`, and translated in the Italian catalogue in `src/unitdeck/i18n.py`; a test fails when a string is missing from the catalogue. If you are not comfortable with Italian, say so in the PR and the maintainer will translate.

## Versioning

Versions follow [Semantic Versioning](https://semver.org/). The installed version comes **only** from git tags `vX.Y.Z` through `setuptools-scm`: never write a version number by hand in code. The first releases are `0.x`.

## Preparing a release

1. Open a PR from `develop` to `main`.
2. In that PR, rename the `## [Unreleased]` section of **both** `CHANGELOG.md` and `CHANGELOG.it.md` to `## [X.Y.Z] - YYYY-MM-DD`, with the same version and date in both files, and add a fresh empty `## [Unreleased]` section above it.
3. The `release-check` job fails if the version is missing or invalid, if the tag `vX.Y.Z` already exists, if the version is not greater than the latest release, or if the Italian changelog does not contain the same version and date. The `branch-origin` job fails if the PR does not come from `develop` or a `hotfix/*` branch.
4. Merge with a **merge commit** (not squash). The `release.yml` workflow then tags the merge commit, builds the `.deb`, publishes the GitHub Release with the changelog section as notes, and, when `main` holds changes that `develop` lacks (hotfixes), opens a PR `main` → `develop` titled `chore: sync main into develop after vX.Y.Z`. After an ordinary release `develop` lacks only the merge commit itself, which is harmless, and no PR is opened: a PR with an empty diff could never pass the required `ci` check.
5. Merge the sync PR, when there is one, into `develop` with a merge commit. Pull requests opened by `GITHUB_TOKEN` do not trigger workflows: if the `ci` check does not start, close and reopen the PR.

`site/index.html` is the project page (https://n1c0p.github.io/UnitDeck/), published by `pages.yml` on every change on main together with the manual page, the screenshots and the icon. The user manual is one Markdown file per language, `src/unitdeck/manual/manual.<lang>.md`, read by the desktop application (*Info → Manual*), by `unitdeck-tui` (`F1`, images left out) and by `site/build_manual.py`, which turns it into `manual.html` for the site: change the text there, in every language, and keep the same sections and images (a test compares them with the English one). A new language is a new `manual.<lang>.md`. The screenshots are generated: those of the desktop application once per language of the manual in `src/unitdeck/manual/img/<lang>/` (shown by the manual, the README and the site), those of the terminal interface in `docs/screenshots/`. After a visible change in either interface run `.venv/bin/python docs/screenshots.py`, which drives the desktop application (Qt offscreen, Fusion style) and `unitdeck-tui` (headless) on the test suite's fake runtime with made-up units. The release assets are the three packages per format (`unitdeck-common`, `unitdeck`, `unitdeck-tui`: `*_X.Y.Z_amd64.deb` and `*-X.Y.Z-1.x86_64.rpm`) with a `.sha256` file each; the in-app update check relies on these names, picks the format from `/etc/os-release` and installs `unitdeck-common` together with `unitdeck`. The package is built on `ubuntu-24.04` runners (see "Building the package" in the README); every push to `develop` builds a preview artifact kept 14 days.

If the release workflow fails, fix the cause and re-run it manually from the Actions tab (`workflow_dispatch`): it is idempotent and exits cleanly when the tag already exists.

### Hotfixes

Create `hotfix/<topic>` from `main`, open a PR to `main` following the release steps above (the changelog gets a new patch version), then open a second PR to bring the fix into `develop`.

## GitHub rulesets

The repository relies on these rulesets (Settings → Rules → Rulesets). Required status checks can only be selected after the workflow has run at least once.

| Target | Rules |
|--------|-------|
| Branch `main` | Restrict deletions; block force pushes; require a pull request (0 approvals); required checks `ci`, `branch-origin`, `release-check`; **no** linear history requirement. |
| Branch `develop` | Restrict deletions; block force pushes; require a pull request (0 approvals); required check `ci`. |
| Tags `v*` | Restrict updates and deletions (creation stays allowed, the release workflow creates them). |
