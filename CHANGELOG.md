# Changelog

All notable changes to `juniper-cascor-client` will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **`util/run_tests.py` runs any subset of the tests locally, with the commands CI runs.** A thin spec over
  `juniper_ci_tools.run_tests`, the shared engine juniper-ci-tools 0.10.0 ships: step 5.1 of § 4.3 in juniper-ml's
  `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md` (option A, which the Overtoad
  ruled on 2026-11-26). It reads `.github/workflows/` on every run, so its lanes cannot drift from CI's, and it
  installs nothing. The engine needed no change for this repo: its `ci.yml` has juniper-data-client's job shape.
  - **A lane is a workflow job that runs pytest,** named by its job id: `unit-tests` (`unit`), `integration-tests`,
    `security` and `slow-or-integration-tests`. A lane runs its job's test steps as CI does: pytest with CI's options,
    the coverage floor (`coverage report --fail-under=${COVERAGE_FAIL_UNDER}`, expanded from the workflow's `env:`),
    the per-file gate, the integration steps' `rc=$?` rule (exit 5 passes), and each step's own `env:` block. The
    Gitleaks scan, Bandit and pip-audit run no test, so they are left out, and `--list` names them.
  - **`all`, the default, is `unit-tests` and `integration-tests`.** `security` (needs the gitleaks binary) re-runs
    `tests/test_gitleaks_pr_scan.py` with the variable that turns its skip into a failure, and
    `slow-or-integration-tests` runs only nightly in CI: each runs when named, or with `optional`.
  - Coverage data, the `--cov-report` files and the JUnit XML go to the run directory under the primary checkout's
    `tmp/run-tests/`, never into the checkout. Without the engine the script prints the `pip install` that adds it and
    exits 3.
  - **The pins.** The `[test]` extra gains `juniper-ci-tools>=0.10.0,<0.11.0`, the script's `ENGINE_REQUIREMENT`:
    every job that collects `tests/` installs `.[test]`, and `tests/test_run_tests.py` loads the runner. `ci.yml`'s
    per-file gate and `dependency-docs` install juniper-ci-tools again after `.[test]`, and move from
    `>=0.9.0,<0.10.0` to the same range, so neither puts 0.9.1 back (`dependency-docs` would have recorded 0.9.1 in
    `conf/requirements_ci.txt`). The jobs that install juniper-ci-tools alone (`ci.yml`'s `docs`,
    `sequence-safety.yml`, `main-verify.yml`) keep `>=0.9.0,<0.10.0`: no lane reads their installs, and 0.10.0
    changed none of the modules they run.
  - `tests/test_run_tests.py` (19 tests, collected by `unit-tests`) pins the spec against the real workflows and
    `docs/REFERENCE.md` through the engine's public API only; the engine's own suite is juniper-ml's
    `juniper-ci-tools/tests/test_run_tests.py`. `docs/REFERENCE.md` § Running Tests Locally documents the runner, and
    `AGENTS.md` points at it.
  - Measured locally with juniper-ci-tools 0.10.0 from PyPI, under Python 3.14.4: `all` passed in 1m03s.
    `unit-tests` had 739 passed and 8 skipped, with both coverage gates (98.18% total); `integration-tests` had 747
    deselected, so exit 5 passed. `security` had 25 passed with a gitleaks binary on `PATH`.
- **CI runs the unit and integration tests on Python 3.15 as well, as informational legs that block nothing.** Phase 1
  of the ecosystem's Python 3.15 migration (the Overtoad's request of 2026-11-14): 3.15 results are reported, and no
  merge, commit or deployment waits on them.
  - `.github/workflows/ci.yml`: `unit-tests` gains `Unit Tests + Coverage (Python 3.15 on ubuntu-latest)` and
    `integration-tests` gains `Integration Tests (Python 3.15)`, each an `include` entry with `experimental: true`.
    Both jobs gain `continue-on-error: ${{ matrix.experimental == true }}`, true on the 3.15 leg alone (the macOS
    leg leaves the flag unset), so a red 3.15 leg leaves `needs.unit-tests.result` and
    `needs.integration-tests.result` unchanged: the Quality Gate, `build` and, on a push to `main`,
    `notify-downstream` are unaffected. Neither context is in ruleset `juniper-cascor-client-rules`.
  - `.github/workflows/scheduled-tests.yml`: the daily `Slow / Integration Tests` matrix gains the same informational
    3.15 leg. Its job name now spells out the `(<version>)` suffix GitHub used to append, so the three existing legs
    post the same names and the new one is `(3.15)`, not `(3.15, true)`.
  - The pattern was measured on juniper-data#538 (run 43655144734): with the 3.15 leg failed on purpose, its check
    read `failure`, the Quality Gate printed `Unit Tests: success` and passed, and every job that needs
    `unit-tests` ran.
  - `requires-python`, the classifiers, the mypy and black targets, pre-commit (still 3.12-3.14) and the
    single-version jobs (`PYTHON_TEST_VERSION` stays `3.13`) are unchanged.
  - `docs/REFERENCE.md`'s CI table gives `unit-tests` its actual matrix, informational leg included. The row read
    "Python 3.11, 3.12, 3.13"; `ci.yml` runs 3.12, 3.13 and 3.14 on Ubuntu and 3.12 on macOS.

### Changed

- **Importing `juniper_cascor_client` adds a `NullHandler` to its top-level logger** (LR-85 of juniper-ml's
  `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md`; PR 3.5 of
  `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`). The package still configures no
  other handler, level or file.
  - **A host that configures no logging no longer gets this package's WARNING and ERROR records on stderr.**
    Until now they reached it through `logging`'s last-resort handler. A host that configures logging, with
    `logging.basicConfig()` or its own handlers, gets every record as before.
  - `tests/test_logging_null_handler.py` imports the package in a fresh interpreter and asserts the one
    `NullHandler`, an unconfigured root logger, and no handler, level or `propagate = False` on any module logger.

- **The run_tests engine pin admits juniper-ci-tools 0.11.x: `juniper-ci-tools>=0.10.0,<0.12.0`** (was `<0.11.0`), in
  the `[test]` extra, `util/run_tests.py`'s `ENGINE_REQUIREMENT`, `ci.yml`'s two later installs and
  `docs/REFERENCE.md`. Pin policy B, which the Overtoad ruled on 2026-11-30 (§ 9.4 of juniper-ml's
  `notes/JUNIPER_2026-11-29_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-0-11-0-DESIGN.md`): a repo already on the shared engine
  widens its ceiling before engine 0.11.0's Release, so one environment can hold the 0.11.x engine that juniper-canopy
  and juniper-deploy will adopt without this repo's runner suite failing its installed-engine range check. The floor
  stays at 0.10.0; it rises only in the pull request whose spec first uses a 0.11.0 field.
- **`agents-md-touch-up.yml` pins `actions/checkout` to a commit SHA (Overtoad ruling 2026-11-03).** It checked out with
  the `v7.0.1` tag, the only tag-only `actions/checkout` in `.github/workflows/`. It now uses
  `3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1`, the commit that tag resolves to and the pin every other
  workflow here uses, so behaviour is unchanged. A census of the nine Juniper repositories' `main` on 2026-11-01 found
  249 `actions/checkout` uses, 242 pinned to that SHA; the seven tag-only ones were this workflow's copies, one per
  repository. juniper-data#503 pinned juniper-data's, and this change is one of the seven that pin the rest.
- **A failed Bandit SARIF upload now fails `Security Scans` on a pull request (Overtoad ruling 2026-10-30).**
  `.github/workflows/ci.yml`'s upload step is `continue-on-error: ${{ github.event_name != 'pull_request' }}`, as in
  juniper-cascor#735. The required `Bandit` check is created by code scanning from that upload, so before this a
  failed upload left the PR waiting for a context that never posted while `Security Scans` stayed green. Now the PR
  shows the failure, with the cause in the step log. Every other event still tolerates it. Found in the 2026-10-08
  flood-3 disposition (juniper-ml `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §8).
- **Temporary files go in the repo's gitignored `tmp/`, never `/tmp` (Overtoad directive, 2026-10-26), and the
  Overtoad's rulings on it are applied.** `/tmp/` is ignored, and `AGENTS.md` § Temporary files carries the rule
  and the rulings, retention included. `juniper-check-doc-links` passes `--exclude tmp` in the pre-commit hook
  and in CI; nothing keeps pytest out of it, and counting scripts are to choose their scope as to `tmp/`
  deliberately (the Overtoad's revised ruling). The repo builds no Docker image.

### Fixed

- **The nightly `scheduled-tests.yml` lane runs again under pytest 9.2.0: it selects `-m integration`.** The workflow
  came from juniper-ml's `notes/templates/ci/scheduled-tests.yml` and kept the template's default selector,
  `-m "slow or integration"`, although the template's TODO 2 says a repo without `slow` markers should use just
  `integration`. This repo registers no `slow` marker and runs pytest with `--strict-markers`. From pytest 9.2.0 an
  unregistered marker in a `-m` expression is a usage error under `--strict-markers`, so every leg exited 4
  (`ERROR: Unknown marker(s) in '-m' expression: slow`) on every nightly run from 2026-10-28, the first to install
  9.2.0, through 2026-11-15. pytest 9.1.1 had accepted the same expression (both measured on 2026-11-15 against a
  two-test project).
  - The selector is now `integration`. It selects what the old one did, since `--strict-markers` already refused any
    test marked `slow`.
  - The step's comment says why, and its exit-5 comment and notice no longer mention `slow`. This repo still has no
    `@pytest.mark.integration` test (the last green run, on 2026-10-27, deselected all 573), so each leg ends on that
    notice until it grows one.

- **The informational Python 3.15 legs no longer show as failed checks when they fail** (the Overtoad's report of
  2026-11-15: the 3.15 checks "are supposed to produce an informational message without affecting the ability of
  code to commit, push, PR, or merge"). #195's job-level `continue-on-error` keeps the Quality Gate green, but a
  failing 3.15 leg's own check still concluded `failure`: a red X and "Some checks were not successful" on the pull
  request, a merge state of `UNSTABLE`, and a failure for `gh pr checks` and any tool that reads every check. Here
  the 3.15 unit and integration legs pass, but the daily `Slow / Integration Tests (3.15)` leg fails, as every leg of
  `scheduled-tests.yml` does, on the pre-existing `Unknown marker(s) in '-m' expression: slow` error. The run
  dispatched on #195's head put that red check on the pull request.
  - Every step of `.github/workflows/ci.yml`'s `unit-tests` and `integration-tests` jobs and of
    `.github/workflows/scheduled-tests.yml`'s `slow-or-integration-tests` job now carries an `id` and
    `continue-on-error: ${{ matrix.experimental == true }}`, so on the 3.15 leg a failing step neither stops the
    job nor turns its check red. A last step, `Report the informational Python 3.15 result`, reports each failed step
    as a `::warning` annotation and as a table in the job summary, and emits a `::notice` when every step passed.
  - The blocking legs are unchanged, because the expression is false on them, and no check changes its name. The
    3.12-3.14 legs of `scheduled-tests.yml` stay red until the marker error is fixed, which this change does not do.
  - Measured on juniper-ml#2578 (head `91591864`): its `Regression Tests (Python 3.15)` check concluded `success`
    while two of its steps failed, and carried a warning annotation naming them.
  - Applied with the script juniper-ml#2578 adds, `util/ad-hoc/2026-11-15_py315_informational_green_legs.py`. It
    edits each workflow as text and re-parses it, and refuses unless the job keeps the same steps in the same order
    plus the report step, every step carries the expression, the ids are unique and no other job changed.

- **`lockfile-update.yml` committed the regenerated lockfile UNSIGNED**, which can block the merge it
  exists to enable. The `required_signatures` ruleset is `~DEFAULT_BRANCH`-scoped, so the plain
  `git commit` + `git push` to `dependabot/pip/**` *succeeded* and left an unsigned commit in the
  branch's history. That is harmless under a squash merge — GitHub authors and signs the squash commit
  itself — but this repo also allows **merge commits and rebase merges**, and both replay the original
  commit onto `main`, where `required_signatures` rejects it. The step now goes through
  `createCommitOnBranch`, which GitHub signs, matching juniper-cascor / juniper-data / juniper-canopy
  and juniper-cascor-worker#180. `CROSS_REPO_DISPATCH_TOKEN` stays the identity so the commit still
  re-triggers CI, and `expectedHeadOid` keeps the compare-and-swap the old push had. **Latent, never
  fired**: every run so far found the lockfile already current and took the "no commit needed" branch.
- **`docs/REFERENCE.md` called `Sequence Safety` advisory and "never a required check"**. Ruleset
  `juniper-cascor-client-rules` (13490605) requires that context on `main`, so a red run blocks the
  merge. #162 corrected the `sequence-safety.yml` header but not this section. The section is now
  titled *(Required)*. It says the check sits outside `ci.yml`'s Quality Gate `needs:`, so a green
  Quality Gate does not mean mergeable, and it gives the ruleset query. It also says the Overtoad labels
  green the context for one PR without clearing `main-verify.yml`, which honours only the
  `Allow-Symbol-Loss:` / `Allow-Docs-Rewrite:` trailers. Three workflow comments made the same
  claim and now match: `main-verify.yml`'s header, plus `sequence-safety.yml`'s concurrency comment
  and References line. Comment text only; the parsed YAML is unchanged.
- **`lockfile-update.yml` could commit an empty lockfile.** The commit step built its
  `createCommitOnBranch` payload with `--arg contents "$(base64 -w0 requirements.lock)"`. A failure
  inside a command substitution used as a command argument does not trip `set -e`, so a failing or
  silent `base64` handed jq an empty string and the step went on to commit an empty
  `requirements.lock`. The step now encodes on its own line, where `set -e` does stop it, and refuses
  an empty payload (`::error::base64 produced an empty payload -- lockfile NOT committed`) before it
  calls gh. **Latent**: the step runs on `ubuntu-latest`, whose GNU `base64` does not fail this way,
  and nothing reaches it here today: the workflow has never run, and this repo tracks no
  `requirements.lock`. Found by the flood-3 evaluation (juniper-ml
  `notes/JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md` §4).
- **The lockfile regen's own failure message could never print: a GraphQL error ended the step at the
  `gh` line** (`lockfile-update.yml`, banner 0.1.1). `gh api graphql` exits 1, not 0, on a response
  that carries GraphQL `errors` (it writes the body to stdout and `gh: <message>` to stderr; cli/cli
  `pkg/cmd/api/api.go`, `processResponse`), and on an HTTP failure. Called bare under
  `set -euo pipefail`, that exit ended the commit step before its `.errors` check, so
  `createCommitOnBranch failed — lockfile NOT committed:` was unreachable and the log would show only
  gh's line. The step now captures gh's exit status and stderr, prints gh's message with the
  `CROSS_REPO_DISPATCH_TOKEN` value masked, and fails with its own diagnostic: the GraphQL `errors`,
  gh's exit status and what to do, or, when the response carries no `errors`, `gh api graphql failed`
  and the branch to check, because that log cannot show whether the commit landed. A successful run
  prints what it printed before. **Latent**: the workflow has never run here, and this repo tracks no
  `requirements.lock`. The new `tests/test_lockfile_commit_gh_failure.py` runs the step's own shell
  against a stub gh that fails as the real CLI does (the body on stdout, then its message on stderr,
  then the exit status): eight cases pin both diagnostics, the mask and gh's exit status, and all
  eight fail against the old step; a ninth pins a successful run's exact output and request. A port of
  juniper-canopy#814, under the Overtoad's ruling 26 (2026-11-12) of the Cursor flood-4 evaluation.
- **Two workflow headers described behaviour their workflows do not have.** `main-verify.yml` said
  the catch-up base is the most recent SUCCESSFUL run. Since #153 the resolver takes the newest of
  the last 20 completed runs whose `Assert screens reached a verdict` step passed, so a run with a
  finding advances the base, and it falls back to the last successful run only after that. Four
  more comments in the file repeated the old claim (the `actions: read` notes in the header and on
  the job, and the base comments in the resolver and screens steps) and now match, as does
  `docs/REFERENCE.md`'s description of the net. `claude.yml` said `ANTHROPIC_API_KEY` is set at the
  org level. This repo is user-owned, so no organization secret reaches it; the key is a repository
  secret (added 2026-10-08), and `docs/REFERENCE.md`'s sentence quoting the old header now quotes
  the new one. Comment text only: `claude.yml` parses identically, and `main-verify.yml` differs
  only in shell comment lines inside its `run:` blocks. Both are flood-3 §4 rows.
- **A pull request's Gitleaks scan now covers every commit in its `base..head` range, and what its merge commits
  changed themselves; gitleaks-action stopped at the 30th commit and dropped what merges brought in (ruling 10 in
  section 8 of juniper-ml's `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`: the port of
  juniper-data#530, as juniper-data-client#260 ported it there).** gitleaks-action v3.0.0 lists a pull request's
  commits with one unpaginated `GET /repos/{owner}/{repo}/pulls/{pull_number}/commits` (30 per page, oldest first)
  and scans `--no-merges --first-parent <page[0]>^..<page[-1]>` (`src/gitleaks.js` at `e0c47f4f…`). Commit 31
  onwards is never scanned, and on a pull request of any length `--first-parent` from the page's last commit drops
  every commit a merge brought into the branch: on juniper-ml#1797 (88 commits) the action logged
  `12 commits scanned.`, one commit of the pull request and 11 already on `main`. **Latent here**: of the 194 pull
  requests before this change (#1 to #195, read on 2026-11-15) the largest had 6 commits, and each of the 28 merge
  commits in the 20 that hold one merged `main` into the pull request, so neither loss cut a scan short. What no
  pull-request scan here saw is what those merge commits changed themselves, such as a conflict resolution: the
  action passes `--no-merges` (#187, three commits and two merges of `main`, logged `3 commits scanned.`).
  - **The fix**, in the `security` job (`Security Scans`) of `.github/workflows/ci.yml`. The action skips
    `pull_request`; `push` and `workflow_dispatch` still run it. `Install Gitleaks (pull request)` downloads the
    same 8.24.3 release tarball and checks it with `sha256sum --check --strict` against `GITLEAKS_SHA256`
    (`9991e0b2…`, the release's `linux_x64` checksum) before unpacking it. `Run Gitleaks over the pull request` is
    juniper-data's step with its shell unchanged: it scans `<base>..<head>` from the event payload with the action's
    detect flags and `--remerge-diff`, refuses a base or head the checkout does not hold and a range that holds an
    octopus merge, reads `git log` through a filter that deletes git's `remerge ...` notes, and fails the way the
    action does (a leak with 1, any other gitleaks failure with its own code). It loads the same `.gitleaks.toml` as
    the action. The redacted report is `gitleaks.sarif` in the `security-reports` artifact; on a pull request the
    action's own `gitleaks-results.sarif` artifact is no longer produced.
  - **The action step now states its engine**, `GITLEAKS_VERSION: "8.24.3"`: the action's default at the pinned SHA
    and the version its log named here (pull request #195's run), so no engine changes. Unset, a bump of the action
    SHA could move the engine on `push` while pull requests stayed on the installed one. Its two stale v2.3.9
    comments now describe v3.0.0; `FORCE_JAVASCRIPT_ACTIONS_TO_NODE24` stays.
  - **Pins**, in the new `tests/test_gitleaks_pr_scan.py` (25 cases, juniper-data-client's file with its comments
    adapted to this repository's `.gitleaks.toml`): six read the workflow, eleven run the scan step's own shell
    under `bash -e` with a stand-in engine, and eight run it with the real engine in scratch repositories that carry
    this repository's `.gitleaks.toml` (a token in the 1st and the 35th commit of a 35-commit range, one a merge
    brought in, one that only a merge commit's own changes hold, a finding's commit and path under a conflict note
    that says `commit`, a clean range, and a clean merge of a base branch that holds a token). The six also pin
    what makes a leak fail the required check: the job keeps its name and has no `if` and no `continue-on-error`,
    the install, the scan and the self-test carry no `continue-on-error`, and the report upload runs after a failed
    scan. The `unit-tests` job runs the file on all five legs, where the real-engine cases skip without a binary. A
    new `Security Scans` step, `Gitleaks pull-request scan self-test (real engine)`, runs it with
    `GITLEAKS_PARITY_REQUIRED=1`, which turns a missing binary into a failure.
    `util/ad-hoc/2026-11-14_verify_gitleaks_pr_scan_tests_are_not_vacuous.py` makes 62 edits, one at a time, each
    undoing one property (two of them weaken `.gitleaks.toml`), and the tests catch each. The action's window is
    reproduced by juniper-data's and juniper-data-client's own scripts, which this change does not copy.
  - Not covered on a pull request, as before: a commit a force-push removed before any run scanned it
    (juniper-data#536 tracks that gap), and whatever a `.gitleaks.toml` or `.gitleaksignore` changed by the pull
    request itself allows.
  - Docs: `docs/REFERENCE.md` § Secret scan (Gitleaks), new. Its `ci.yml` **Triggers** line no longer lists the
    `feature/**` and `fix/**` push globs, which `ci.yml` dropped on 2026-08-13 (the comment on its `push:` says so).
- **PyPI now receives the files TestPyPI took: `publish.yml` builds once, and the run checks every upload by sha256
  against TestPyPI** (the Overtoad's directive of 2026-11-15: "deploy to pypi should send the same artifact that was
  already sent to testpypi. an identical hash check, of the artifacts after testpypi deploy and prior to pypi deploy,
  might also be helpful here to prevent this from slipping through the cracks again."). `publish.yml` ran
  `python -m build` in its TestPyPI job and again in its PyPI job, so PyPI served a second build of every release:
  0.8.0's wheel is `1333cd49…` on PyPI and `839a547f…` on TestPyPI, and its sdist `d8f9abef…` against `8e89be1f…`;
  0.7.0's files differ the same way. This ports juniper-cascor's fix (juniper-cascor#763, #767), template verbatim.
  - **Build once.** A new `build` job, `Build and Validate`, runs the same commands once (`pip install build twine`,
    `python -m build`, `twine check dist/*`, Python 3.12), records the files' sha256 in `SHA256SUMS` and uploads
    `dist/` and `SHA256SUMS` as one artifact, `juniper-cascor-client-dist`, kept 90 days so it outlives the `pypi`
    gate (at most 30 days) and the 30-day re-run window. On a re-run attempt its first step,
    `Reuse an earlier attempt's artifact`, finds that artifact and skips the rest of the job. It carries the guard
    `startsWith(github.event.release.tag_name, 'v')`; every release of this repository is tagged `v<version>`.
  - **TestPyPI.** `Publish to TestPyPI` downloads the artifact, checks it against `SHA256SUMS`, uploads it, and
    requires TestPyPI's JSON for the version to list exactly those files with those sha256 (polled up to 20 times,
    15 s apart, for CDN lag; another sha256 fails at once). Its checkout, setup-python and install check stay; the
    install check now quotes its requirement, which clears actionlint's SC2086 (info) there.
  - **PyPI.** `Publish to PyPI` keeps its `pypi` environment and gate, no longer checks out or builds anything, and
    uploads the same artifact after checking it against `SHA256SUMS` and TestPyPI's JSON again; PyPI's JSON is
    checked after the upload.
  - **Only the jobs that upload hold `id-token: write`.** The workflow's `permissions` is `{}`: `Build and Validate`
    gets `contents: read` and `actions: read`, `Publish to TestPyPI` `contents: read` and `id-token: write`, and
    `Publish to PyPI` `id-token: write`.
  - **Recovery, in the Overtoad's order (ruling of 2026-11-15).** A `workflow_dispatch` from the release tag with
    `republish_from_testpypi` runs only `Republish the tested files (dispatch only)`, behind the same `pypi` gate: it
    copies TestPyPI's files for the version to PyPI, each checked against TestPyPI's JSON and, while it exists, the
    release run's `SHA256SUMS`, and builds nothing. It copies those files whatever the release run concluded, so it
    applies only when that run's TestPyPI job succeeded or failed on index lag alone. If that fails, within 30 days
    of the release run use "Re-run failed jobs" on it; otherwise cut a new patch version, which is also the only fix
    for a broken package (a TestPyPI job that failed after its upload for a real reason). Never "Re-run all jobs".
    `docs/REFERENCE.md` § CI/CD Pipeline Reference carries the ladder and the dispatch command.
  - Pinned by the new `tests/test_publish_one_artifact.py` (69 cases), ported from juniper-cascor's: the wiring,
    what this workflow kept, each job's exact step list, no `continue-on-error`, the install check's script and the
    uploads' inputs exactly, every template block and the republish job byte-identical to juniper-cascor's, and
    rehearsals that run each template step's own Python against a stand-in index and GitHub API on 127.0.0.1.
- **The republish job copies nothing a release run did not pass, and the install check can mint no credential**
  (rulings 1 and 2 of 2026-11-16; the port of juniper-cascor#777, the one-artifact template's sweep, to the entry
  above, template verbatim).
  - **The install check has a job of its own** (ruling 2). `Verify the TestPyPI install` needs `Publish to TestPyPI`,
    and `Publish to PyPI` needs both. It runs the package TestPyPI serves, so it holds `contents: read` alone: no
    environment and no `id-token`. Until now the check ran in the TestPyPI job, so pip and the check ran with that
    job's OIDC token-request variables in their environment (the check read only the package's metadata). It keeps its
    `setup-python` (3.12), its `--no-deps` install from TestPyPI alone and its metadata check, now run from
    `$RUNNER_TEMP`; it reads the release's tag through the step's `env`, never pasted into the script by an expression,
    and it checks nothing out. `Publish to TestPyPI` drops its checkout and `setup-python` and holds `id-token: write`
    alone, so the job that can mint runs only the template steps and the upload. The new job's name holds "TestPyPI",
    so juniper-ml's release-train ceremony reads its failure as `HALT_TESTPYPI`.
  - **The install retries, then names index lag.** After its 30 s wait it makes the template's 5 tries, 10 s apart,
    and after the fifth failed install fails with "… is not installable from TestPyPI after 5 tries (index lag?):
    Re-run failed jobs; a real failure repeats".
  - **The check finds the package, not only its metadata** (R4-5 of the sweep's review). `importlib.util.find_spec`
    locates `juniper_cascor_client` without running it (an import needs `requests`, `websockets` and
    `juniper-cascor-protocol`, absent under `--no-deps`), and the check fails unless it is found with an origin, through
    `SystemExit`, which `PYTHONOPTIMIZE` keeps where it would strip an `assert`. A wheel that held the metadata alone
    passed before.
  - **The republish job refuses unless the tag's release run passed its TestPyPI jobs** (ruling 1).
    `Find the release run's artifact` takes the tag's newest release run, whether or not its artifact has expired, and
    refuses unless `Publish to TestPyPI` and `Verify the TestPyPI install` concluded success in their latest attempt
    (`GET actions/runs/{id}/jobs?filter=all`, each job's record with the highest attempt); it refuses as well when the
    tag has no release run. Until now it copied TestPyPI's files whatever the release run's jobs concluded.
  - **`PUBLISH_TAG_PREFIX: v`**, the template's third parameter: the republish job takes the version from a tag only
    after it, so a `juniper-cascor-client-v<version>` tag is refused before any request. The build guard repeats the
    prefix, since a job-level `if:` cannot read `env`, and its comment notes that a future `rc*` or `hf*` tag
    convention must widen it.
  - **Comments**, from the template: the republish job's no longer says the ceremony never reads a dispatch run (since
    juniper-ml#2592 its monitor does), and the PyPI job's says TestPyPI's record witnesses the files the run built,
    whose wheel the install check installed.
  - **Docs.** `docs/REFERENCE.md` § CI/CD Pipeline Reference states the install job and the republish job's gate, and
    the ladder's new facts: when rung 1 refuses; that a TestPyPI job which failed on index lag is re-run ("Re-run
    failed jobs" uploads the same bytes, which the index accepts) while a failed install check needs a new patch
    version; that a failed `Verify PyPI serves exactly these files` comes after the upload; and which tags the ladder
    covers.
  - **Pins**, in `tests/test_publish_one_artifact.py` (121 cases, 69 before): the new job's name, `needs`,
    permissions and lack of an environment; the PyPI job needing both TestPyPI jobs; each job's keys, runner and exact
    steps; no `continue-on-error` and no `if:` beyond the listed ones; no `PIP_*` variable in any `env`; each build
    step's command; the install step's exact script and commands, run from `$RUNNER_TEMP`; no `skip_existing` and no
    `attestations: false`; retention of exactly 90 days; the workflow's name ending in "to PyPI"; and the prefix with
    its guard. The template blocks and the republish job are pinned by the sha256 of each with every `uses:` line
    reduced to its action's name (SWEEP item 23), so a Dependabot bump of an action needs no re-port, and a new case
    pins each action to one ref. The rehearsals run the new find step against the stand-in GitHub API (no release run,
    a failed upload, a failed or unfinished install check, a failed build, a job a re-run carried over, with and without
    GitHub's copies, a failure a re-run repaired, a "Re-run all jobs" whose second attempt failed, each listing order, a
    listing over two pages, an older run that passed behind a newer one that failed, and both prefixes), the fetch step
    against a release run and a TestPyPI that name different files, the install step's own shell against stand-in
    `pip`, `python` and `sleep`, and its package check against a real interpreter, `PYTHONOPTIMIZE` set or not. Each of
    38 edits to a copy of the workflow, one at a time, fails the tests.
- **`docs/REFERENCE.md` gives both causes of a failed `Verify PyPI serves exactly these files`.** #206's text gave
  only a mismatch (PyPI lists a file this run did not build, or another sha256), which needs a new patch version. A
  check that gave up waiting is index lag: the files are already on PyPI, and "Re-run failed jobs" on the run whose
  check gave up, within 30 days of it, re-uploads the same bytes and repeats the check, behind a fresh `pypi` approval.

## [0.8.0] - 2026-09-05

### Added

- **`backoff_factor` is constructor-configurable** (defect-register `APD-CCLIENT-013`). The retry
  backoff was hardcoded to `DEFAULT_BACKOFF_FACTOR` at session build; both sibling clients expose
  it as a constructor parameter. Inserted in the sibling position (before `api_key`) — an
  ecosystem census found no call passing more than one positional argument, so nothing rebinds.

### Changed

- **Retry backoff is jittered — `backoff_jitter` is passed to urllib3's `Retry`** (defect-register
  `APD-ECO-002`). Without it, every client instance that tripped the same transient outage retried on
  an *identical* schedule, so a service that was already failing took a synchronised herd on each
  backoff step. urllib3 applies jitter as an **absolute additive term**
  (`backoff_value += random.random() * backoff_jitter`), not a proportional one, so the new
  `DEFAULT_BACKOFF_JITTER` is matched to `DEFAULT_BACKOFF_FACTOR` (0.5) — a full window of spread on
  the first retry, the step that carries the most callers. **No dependency floor moves**:
  `backoff_jitter` arrived in urllib3 2.0.0 and this package already pins `urllib3>=2.0.0`. Retry
  counts, allowed methods and the status forcelist are untouched, so retry *behaviour* is unchanged —
  only its timing is decorrelated. `tests/test_retry_policy.py` pins the constant's presence, its
  positivity (a `0.0` would silently restore the herd while leaving the call site looking correct),
  and — the decisive arm — that 200 sampled backoffs actually differ.

- **`create_network` is fully typed — the server's 14 `NetworkCreateRequest` fields as keyword-only
  `Optional` parameters, with `**extra` demoted to a loud forward-compat channel** (defect-register
  `APD-CCLIENT-011`). The old `**kwargs: Any` surface typed none of its 11 documented parameters,
  claimed three were "(required)" when the server defaults every field, still advertised
  `epochs_max` after it left the server's create surface — and its blind pass-through fed the
  server's silent-ignore behavior, where a typo'd hyperparameter vanishes without a trace (that is
  exactly how retired `epochs_max` senders keep "working"). Now: only parameters the caller sets are
  sent (server defaults stay authoritative); `init_output_weights` / `optimizer_type` /
  `activation_function_name` are deliberately `str` rather than duplicated Literals so a newer
  server's registry additions stay callable from an older client (the server 422s bad values);
  unknown keys still forward via `**extra` — canopy's dict-splat adapter keeps working unchanged —
  but now log a WARNING naming the keys. `FakeCascorClient.create_network` mirrors the signature
  exactly (pinned by a parity test); its stricter-than-server validation posture (requiring
  `input_size`/`output_size`/`learning_rate` that the real server defaults, and defaulting the
  retired `epochs_max` into its config) is an **observed divergence deliberately left unchanged**
  and recorded with the register close.

- **`auto_pong` is keyword-only on all three WS stream constructors** — `CascorTrainingStream`,
  `CascorControlStream`, and `FakeCascorTrainingStream` (defect-register `APD-CCLIENT-012`). A
  trailing positional-or-keyword boolean made `CascorTrainingStream("ws://h", None, None, False)`
  legal and unreadable, and any future parameter inserted before it would silently rebind the
  boolean. **Breaking only for positional calls reaching that slot**: an ecosystem census found no
  construction passing more than one positional argument and every `auto_pong` use already by
  keyword. The fake mirrors the boundary so consumer tests fail exactly as production would; a
  signature-pin test holds all three. The legacy `auto_pong=False` posture's missing removal date
  — the row's other half — is the deprecation-machinery question tracked by open `APD-ECO-007`.


- **Removed the redundant `pass` statements from the exception subclasses** (defect-register `APD-CCLIENT-010`). The register filed eight; `APD-CCLIENT-004`'s fix had already given the base class a real body, so **seven** remained. A docstring is a complete class body; the `pass` lines were dead weight. No behavioural change; the whole suite passes untouched.

### Deprecated

- **`auto_pong=False` is deprecated and will be removed in 0.9.0** (defect-register
  `APD-ECO-007`, which owns the removal-date half of `APD-CCLIENT-012`). Constructing any of
  `CascorTrainingStream`, `CascorControlStream` or `FakeCascorTrainingStream` with the legacy
  posture now emits a `DeprecationWarning` naming the removal version.

  **Why dated rather than kept.** It shipped as a *silent* opt-out: no warning either way and no
  removal stated. The source primer names the consequence — "the risk is that the flag never goes
  away: nothing tells you who still sets it" — and contrasts it with the `juniper-data-client`
  alias deprecation, which is "warned, dated, loud" and whose "dated window turns a deprecation
  from a permanent tax into a plan". A fleet census answered the open question: **zero** production
  users. Every occurrence across juniper-canopy / cascor / cascor-worker / data / recurrence / ml is
  absent; all eleven in this repo are its own tests.

  **The escape hatch is not being taken away silently.** `auto_pong=False` remains legitimate for a
  relay that forwards pings, and the warning says so: if you need it, say so before 0.9.0 and the
  posture can be kept deliberately. Removal version lives in
  `constants.AUTO_PONG_REMOVAL_VERSION`.

  **The fake warns too**, at its own `stacklevel` (3, versus production's 4, because it sets
  `_auto_pong` directly rather than through `_init_liveness`). A consumer migrating against the fake
  must see the same deprecation production emits — the #91 fake-parity lesson. Both levels are pinned
  by tests asserting the warning is attributed to the *caller's* file; a mutation on either fails
  exactly its own arm.

### Fixed

- **Validation errors keep their per-field structure now that cascor wraps 422 in its envelope**
  (defect-register `APD-CCLIENT-008`). `_handle_response` reads the structured list from
  `error.detail` when the envelope carries one, so `exc.detail` still receives
  `[{"type", "loc", "msg", ...}]` rather than a flattened prose summary.

  **This is the client half of a coordinated change**; the server half is juniper-cascor#610.
  cascor's API-09 migration declared itself complete while never registering a
  `RequestValidationError` handler, so Pydantic field-validation 422s kept returning a bare
  `{"detail": [...]}` while every other error returned the envelope. That drift is what this
  client's two-envelope sniff existed to absorb -- the row was filed against the client, but the
  defect was on the server. cascor now wraps 422, moving the list to `error.detail`.

  Without this change a client talking to a fixed cascor would take the envelope branch, read
  `error.message`, and silently lose which field failed -- the exact regression `juniper-data`
  recorded on `APD-DATA-013`. Mutation-tested: reverting to `error.message` fails 3 arms.

  The legacy top-level `detail` branch is **retained and now labelled a compatibility shim**, not a
  live shape: a current cascor never takes it, and it exists so this client keeps working against a
  pre-completion deployment. Two regression guards pin that preferring `detail` unconditionally would
  be wrong -- `HTTPException` routes carry `error.detail: None`, and a string `error.detail` is prose
  rather than structure; in both cases `error.message` must still win.


- **The HTTP adapter now sets `pool_connections` alongside `pool_maxsize`** (defect-register
  `APD-CCLIENT-009`). Both siblings set the pair explicitly (10/10); omitting one here left it on
  urllib3's default — silent sibling drift rather than a decision. New `DEFAULT_POOL_CONNECTIONS`
  constant; both knobs pinned by test.
- **mypy targets 3.12, matching `requires-python >=3.12`** (defect-register `APD-CCLIENT-007`).
  The strict gate was type-checking a Python this package refuses to install on. A new drift test
  pins `[tool.mypy] python_version` to the `requires-python` floor so the two cannot drift apart
  again.

- **A raising message listener no longer tears down the training stream** (defect-register
  `APD-CCLIENT-006`). `_dispatch` ran each registered callback bare while its neighbour
  `_dispatch_disconnect` — same file, same author — wrapped each in try/except; and because
  `_dispatch` runs inside `stream()` *before* the yield, one faulty `on_metrics`/`on_state`/…
  listener killed the whole iterator (and `listen()`), skipped every later listener for that
  message, and masked the fault as a stream failure. The guard is now ported: each callback is
  isolated, the fault is logged at ERROR with the message type (`logger.exception`, matching the
  disconnect path), subsequent listeners still run, and the message still reaches the stream's
  consumer. Same-file inconsistency class — nothing structural catches these; recorded in the
  register's §2.3 table.

- **The base URL is now normalised and validated — a hostless `base_url` fails at construction with the new `JuniperCascorConfigurationError`** (defect-register `APD-CCLIENT-005`). This was the only Juniper client with *neither* scheme defaulting *nor* host validation: `base_url.rstrip("/")` was the entire treatment, so a schemeless host, a `/v1`-suffixed base (which then produced a broken double-`/v1` `api_url`), or an empty/hostless value all passed silently and failed opaquely on the first request. `_normalize_url` — ported from the sibling clients, juniper-recurrence-client being the reference — now strips whitespace, defaults the `http://` scheme, rejects an empty host with the typed error, drops a trailing slash and strips a trailing `/v1`. Two hardenings beyond the sibling port, both from a confirmed review finding on this PR: scheme matching is **case-insensitive** (RFC 3986 — a case-sensitive check would re-prefix `HTTPS://host` into `http://HTTPS://host`, a silent TLS downgrade sending the API key over HTTP to hostname `https`), and the guard reads `parsed.hostname` rather than `netloc` (netloc accepts a userinfo-only `http://user:secret@` as truthy; hostname is `None` for it). The siblings carry the same two flaws and are being fixed to match. The new `JuniperCascorConfigurationError` completes the sibling exception alignment (both other clients already carry one) and subclasses `JuniperCascorClientError`, so a consumer catching the base still catches it. The WS stream classes (`CascorTrainingStream` / `CascorControlStream`) keep their separate `rstrip`-only treatment — the `ws://` scheme family needs its own defaulting rules and is deliberately out of this change's scope.
- **`JuniperCascorServiceUnavailableError` is reachable again — retry exhaustion now surfaces the typed error with its real status** (defect-register `APD-CCLIENT-002`). urllib3 defaults `raise_on_status` to `True`, so once the retries for a `status_forcelist` code ran out it raised `MaxRetryError`; requests surfaced that as `RetryError`, a plain `RequestException`, which `_request`'s generic handler flattened into `JuniperCascorClientError` **before** `_handle_response` could classify it. The 503 arm there — and therefore the `JuniperCascorServiceUnavailableError` type itself, which is publicly exported — was dead code in **every client built with retries**, i.e. every production client. Setting `raise_on_status=False` leaves the retrying itself completely unchanged and alters only the give-up path: the final response is returned rather than raised, so a 503 that outlives its retries now raises `JuniperCascorServiceUnavailableError` with `status_code=503`, and 429 / 502 / 504 carry their real status instead of `None`. Transport failures (refused connection, DNS, timeout) produce no response and are unaffected. **Non-breaking**: the typed error subclasses `JuniperCascorClientError`, so any consumer catching the base still catches it. Note for anyone auditing coverage: every pre-existing 503 test mounts `HTTPAdapter(max_retries=0)` first, which is why the dead branch went unnoticed — the coverage proved the branch worked under a configuration production never uses. The new arms use a retrying client.
- **Exceptions now carry `status_code`, `detail` and `response`** (defect-register `APD-CCLIENT-004`, which absorbed the retired `APD-CCLIENT-003`). `_handle_response` computed the status and then dropped it on four of its five branches, so a 400 and a 422 both raised `JuniperCascorValidationError(error_msg)` and were **byte-identical** — the only way to tell them apart was substring-matching the message. Those were one defect, not two: the branches were indistinguishable *because* the type carried no status. The base `JuniperCascorClientError.__init__` now accepts keyword-only `status_code` / `detail` / `response`, and every branch passes them. **Backward compatible**: the new parameters are keyword-only, so the 29 single-positional-message raises in `FakeCascorClient` and every consumer call site are unchanged, and locally raised errors (connection, timeout, retry-exhausted) simply report `status_code=None`.
- **A FastAPI 422 `detail` list is no longer surfaced as a Python repr.** `body.get("detail", ...)` returns a *list* of error objects for a 422, and that list was passed straight to the exception, so `str(exc)` was an unparseable repr. The structure is now attached to `exc.detail` **unmodified** while the message renders it as `body.input_size: Field required` via a new `_render_error_detail` helper. This is the same defect juniper-data-client tracks as `APD-DCLIENT-003`; it had never been recorded against this client.
- **`FakeCascorClient` mirrors the real status codes.** It claims full API parity, so a double raising the right type with `status_code=None` would let a consumer's test pass against behaviour production does not have. 404 for not-found, 409 for conflict, and 422 for the two validation sites (the real service validates those inputs with pydantic `Field(ge=1)` and `Query(ge=, le=)`, which FastAPI answers 422 rather than 400). Its one local-state error ("Client is closed") deliberately carries no status.
- **Exception context survives `pickle` and `copy`.** `BaseException.__reduce__` returns `(cls, args, self.__dict__)` whenever the instance dict is non-empty, so the keyword-only context is restored automatically — but only while `args` holds exactly the constructor's positional message, which is the invariant `test_context_survives_pickle_and_copy` pins (the failure mode flake8-bugbear's `B042` warns about). An interim `__reduce__` override that reproduced this default byte-for-byte was removed with the `APD-CCLIENT-010` cleanup below; its stated rationale — that the default rebuilds from `args` alone — was wrong, and the same correction has landed in juniper-service-core and juniper-data-client.

This is a port of the convention established in [juniper-data-client#158](https://github.com/pcalnon/juniper-data-client/pull/158). The three Juniper clients are separately released packages with no shared code, so nothing mechanical keeps them aligned; the alignment is a convention carried by each package's tests and AGENTS.md.

## [0.7.0] - 2026-07-11

### Added

- **CL1 — WebSocket heartbeat handling (root fix for the 40s control-WS kill).** The cascor server (C3 contract; heartbeat shipped in cascor#133) sends an application-level `{"type":"ping","ts":<float>}` on both `/ws/training` and `/ws/control` every `ws_heartbeat_interval_sec` (default 30s) and closes the connection when the client sends nothing within `ws_heartbeat_pong_timeout_sec` (default 10s) of a ping. This client implemented no ping handling at all: on `/ws/control` nothing even read the socket until the first `set_params` (the recv loop started lazily), so an idle control connection was killed 40s after connect — the 2026-07-10 incident, where canopy's control WS died at 18:17:03 and every hot-parameter push for the next 12+ hours burned its WS window against the half-open corpse before falling back to REST. Both stream classes now answer pings automatically with `{"type":"pong"}` (`auto_pong: bool = True` constructor kwarg on `CascorTrainingStream` and `CascorControlStream`; `auto_pong=False` restores the legacy yield-the-ping behaviour for consumers that reply themselves), and `CascorControlStream.connect()` starts the background recv loop eagerly so pings are answered from the moment the connection exists (`command()` consequently always routes through the `command_id` correlation path after `connect()`; the direct-recv path remains as a fallback and now skips/answers pings so a ping can never be returned as a command response). New constants `WS_MSG_TYPE_PING` / `WS_MSG_TYPE_PONG`.
- **Liveness surface for consumers (the seam canopy's supervisor hardening consumes).** Both stream classes (and `FakeCascorTrainingStream`) expose: `is_connected` (property — underlying `websockets` protocol state is OPEN; detects processed closes, which the historical `_ws is not None` idiom could not), `is_alive(window_sec=DEFAULT_LIVENESS_WINDOW_SEC)` (connected AND at least one inbound frame within the window — detects half-open sockets that `is_connected` alone cannot; default window 90s = three missed 30s server heartbeats), `last_frame_at` (wall-clock epoch seconds of the last inbound frame), and `pongs_sent` (count of automatic pong replies). A successful `connect()` counts as the first liveness evidence.

### Changed

- **`ping` is a recognized transport frame — no more per-30s `unrecognized_ws_frame` spam.** Heartbeat pings are consumed by the transport layer before envelope validation, so they no longer emit `juniper_cascor_client_unrecognized_ws_frame` warnings (~2,400 of them in the 2026-07-10 session, mirrored again by canopy's relay) nor increment the unrecognized-frame counter.
- **Unrecognized-frame warnings now carry the frame type in the message text.** `record_unrecognized_frame` logs `juniper_cascor_client_unrecognized_ws_frame type=<type> endpoint=<endpoint>` instead of the bare constant string whose diagnostic payload lived only in the `extra` dict (dropped by standard `%(message)s` formatters — the incident's thousands of zero-diagnostic-value warnings). The stable prefix is preserved for log-grep continuity; the Prometheus counter and `extra` keys are unchanged.
- **`FakeCascorTrainingStream` parity (the #91 lesson):** accepts `auto_pong`, consumes injected `{"type":"ping"}` frames (counted in `pongs_sent`, never yielded) under the default posture, yields them under `auto_pong=False`, and implements the full liveness surface (`is_connected` / `is_alive` / `last_frame_at` / `pongs_sent`).
- `__init__.__version__` corrected to match `[project].version` (had been left at `0.4.0` while the package shipped 0.5.x/0.6.x).

### Compatibility

- New client against old server (heartbeat present since cascor#133): pongs are answered as the server always expected — strictly better. Old client against new server (cascor C3): unchanged failure mode for idle control connections (closed after the pong window; C3 makes the close observable with a valid close code + reason instead of a silent half-open), and canopy's relay keeps `/ws/training` alive via its own pong workaround, which the new client makes redundant (the relay simply never sees pings anymore). No wire-format or public-API removals; pure-additive surfaces.

## [0.6.0] - 2026-07-11

### Added

- **`FakeCascorClient._request` — in-memory parity for the real client's private escape hatch.** juniper-canopy's `CascorServiceAdapter` drives the cascor dataset-staging and experimental-functions endpoints through `JuniperCascorClient._request` (the "public-but-private" escape hatch documented in cascor #242 — the client still has no first-class methods for those routes), and canopy #438 put that path on canopy's trivial-case Start-Training flow (`_ensure_first_start_dataset` → `get_pending_dataset()` / `stage_dataset()`). The fake previously did not implement `_request` at all, so any canopy test driving `ServiceBackend.start_training()` against `FakeCascorClient` crashed with `AttributeError: 'FakeCascorClient' object has no attribute '_request'` the moment the real `juniper-cascor-client` package was installed (canopy's CI conftest stub masks the gap — its `juniper_cascor_client.testing` importorskip means the affected tests only run against the real package, i.e. on developer machines). The new method mirrors the real signature (`method, path, json=None, params=None`; signature parity pinned by a new conformance test) and answers the five routes canopy drives, with response `data` shapes copied from the cascor server handlers (`src/api/routes/training.py` + `admin.py`): `POST /training/dataset` (stage; empty body clears, `{"status": "staged"|"cleared", "config": ...}`), `DELETE /training/dataset` (`{"status": "cleared", "discarded": <prior-or-null>}`), `GET /training/dataset/pending` (`{"pending": <cfg-or-null>}`), and `GET`/`POST /admin/experimental_functions` (`{"enabled": bool}` / `{"experimental_functions_enabled": bool}`). Unknown routes raise `JuniperCascorNotFoundError` exactly like a real 404; closed-client and `error_prone`-scenario injection behave like every other fake method. `FakeCascorClient.start_training` now also **consumes** any staged config on a successful start, mirroring cascor #396's consume-on-start so the canopy pending banner clears after a start. New regression class `tests/test_fake_client.py::TestPrivateRequestEscapeHatch` (9 tests) pins the signature parity, all five route round-trips, the 404 behaviour, closed-client refusal, and the consume-on-start. Pure-additive: no existing public API or wire shape is touched.

## [0.5.0] - 2026-05-29

### Added

- **E.2 PR-2-A (juniper-ml STACK_REGRESSION_CORRECTIONS_2026-05-27 §E.2)**: `CascorTrainingStream` and `CascorControlStream` now accept an `origin: Optional[str] = None` keyword argument that is forwarded to `websockets.connect(..., origin=…)` when set. Pure-additive change: callers that do not pass `origin=` (and do not set the new `JUNIPER_CASCOR_WS_ORIGIN` env var) preserve the pre-0.5.0 behaviour of sending no Origin header — backwards-compatible for every existing CLI / test / direct-Python consumer. The new `WS_ORIGIN_ENV_VAR: str = "JUNIPER_CASCOR_WS_ORIGIN"` constant in `juniper_cascor_client/constants.py` documents the env-var alias. Required for server-to-server callers against cascor's `/ws/control` because juniper-cascor#129 makes the endpoint fail-closed against missing Origin: prior to this release, juniper-canopy's `ControlStreamSupervisor` could not connect from inside docker compose (canopy hostname's WS upgrade carries no Origin → cascor 403 → 30-second reconnect loop). The juniper-canopy companion PR threads the configured Origin (default `http://juniper-canopy:8050`) through `CascorServiceAdapter` to `CascorControlStream(origin=…)`. New regression at `tests/test_ws_client.py` (4 tests across both stream classes) pins both branches: `connect(..., origin=…)` is forwarded only when the Origin attribute is set, and the kwarg is omitted otherwise so the M2M-no-Origin default that worker / training paths rely on is preserved.

- **API-06 / XREPO-17** (v7 roadmap §7985 / §14322): new `CascorTrainingStream.on_candidate_progress(callback)` callback registration method (and matching `FakeCascorTrainingStream.on_candidate_progress(callback)` in the `juniper_cascor_client.testing` subpackage) closes a previously-silent gap where the cascor server's `candidate_progress` WS frames (broadcast during the candidate-training phase via `juniper-cascor/src/api/websocket/messages.py:165` `create_candidate_progress_message`, wrapping the shared `CandidateProgressEnvelope` already in `juniper-cascor-protocol`) could pass through the client's dispatch loop without surfacing to a consumer-registered handler. Pure-additive change: new public method + new module-level `WS_MSG_TYPE_CANDIDATE_PROGRESS: str = "candidate_progress"` constant in `juniper_cascor_client/constants.py`. No existing public API or wire-format is touched; consumers that did not previously care about candidate-training progress are unaffected. The fake helper uses the bare string literal `"candidate_progress"` to match the existing `on_metrics` / `on_event` etc. convention in `fake_ws_client.py` (the real `ws_client.py` uses the new constant for symmetry with the other registration methods). New regression at `tests/test_fake_ws_client.py::TestFakeCascorTrainingStream::test_on_candidate_progress_callback` exercises the registration + dispatch path end-to-end with a representative payload `{"candidate_id": 0, "epoch": 5, "correlation": 0.42}`. Tracks API-06 in the v7 outstanding-development roadmap §21 (cross-references XREPO-17 in §11).

## [0.4.0] - 2026-05-23

### Changed (potentially breaking)

- **METRICS-MON R2.2.4 / seed-05**: `juniper-cascor-client` now consumes the shared `juniper-cascor-protocol>=0.1.0` package as a runtime dependency and validates every inbound `/ws/training` and `/ws/control` frame against its canonical Pydantic envelope models. Validation is purely **observational** — the wire-format dict is yielded / passed to callbacks unchanged so the public `stream()`, `on_metrics`, `on_state`, `on_topology`, `on_cascade_add`, `on_event`, `command()`, and `set_params()` APIs are byte-compatible with the pre-migration behaviour. **Python floor bumped to `>=3.12`** (was `>=3.11`) to match the cascor server and the protocol package; `Programming Language :: Python :: 3.11` classifier removed. **New observability surface**: when an inbound frame fails validation (unknown `type`, missing required field, wrong field types) the client emits a structured WARNING log line `juniper_cascor_client_unrecognized_ws_frame` with `type` and `endpoint` extra keys, and (when `juniper-cascor-client[observability]` is installed) increments a new Prometheus counter `juniper_cascor_client_unrecognized_ws_frames_total{type, endpoint}`. The `type` label is bounded by the same R1.1 cardinality discipline the protocol package uses (first 16 distinct unknowns tracked verbatim per process; subsequent unknowns collapse to `"_unmatched"`) so an attacker emitting many distinct frame types cannot inflate label cardinality. New optional extra `[observability]` adds `prometheus-client>=0.20.0`. New chaos-coverage test suite at `tests/test_inbound_validation.py` (10+ tests) pinning: known envelopes pass through unchanged, unknown types are observed but not rejected, malformed payloads do not crash `stream()`, the cardinality bound holds, and the counter degrades gracefully when `prometheus-client` is not installed. See [`notes/code-review/METRICS_MONITORING_R2.2_WS_FRAME_SCHEMA_DESIGN_2026-04-29.md`](https://github.com/pcalnon/juniper-ml/blob/main/notes/code-review/METRICS_MONITORING_R2.2_WS_FRAME_SCHEMA_DESIGN_2026-04-29.md) in juniper-ml.

### Added

- **API-09 PR 2 of 3 (juniper-cascor-client side)**: explicit regression coverage at `tests/test_api_09_dual_shape_error_parser.py` (23 tests) pinning `_handle_response` against all three error-response shapes cascor can emit during the API-09 deprecation window: (1) **legacy** `{"detail": "..."}` (pre-PR-1 cascor, FastAPI default `HTTPException` shape), (2) **envelope-only** `{"status":"error","error":{"code","message","detail"},"meta":{...}}` (post-PR-3 cascor; also pre-PR-1 `ValueError`/`Exception` handler output), and (3) **dual-shape** envelope + top-level `"detail"` alias (cascor PR 1 ↔ PR 3 deprecation-window output). Investigation while preparing this PR surfaced that the dual-shape parser was **already shipped** in `client.py:_handle_response` on 2026-02-21 (commit b0a636a3), months before the API-09 migration design doc was written — the existing `if isinstance(body.get("error"), dict): ... else: body.get("detail", ...)` logic correctly prefers `error.message` over the top-level `detail` alias when both are present, so juniper-cascor-client requires **zero production code changes** for the API-09 migration. The new tests pin all three shape paths (including a divergent-mock case that asserts `error.message` wins over a deliberately-different `detail` alias, and defensive fallback paths for non-JSON `text/html` bodies and JSON bodies missing both keys) so a future refactor of `_handle_response` cannot silently drop one of the branches. The juniper-ml `[clients]` extra pin (`juniper-cascor-client>=0.3.0`) already admits the current `0.4.0` release so no pin bump is required. Tracks API-09 in the v7 outstanding-development roadmap §21; design doc at `juniper-cascor/notes/API_09_ERROR_ENVELOPE_MIGRATION_DESIGN_2026-05-21.md`; cascor PR 1 = #293, cascor PR 3 (alias drop) ships after this.

- **`util/test_agents_md_version_drift.py`** -- portable port of juniper-ml's lint test pinning `AGENTS.md`'s `**Version**:` header to `pyproject.toml`'s `[project].version`. Catches the failure class where a `pyproject.toml` bump leaves the agent-facing contract stale. Bundled with a one-line `AGENTS.md` bump 0.3.0 → 0.4.0 to clear the pre-existing drift this lint surfaces. Wired into the CI tests job next to the existing `test_workflow_script_paths.py` lint.

- Track 5B — CI-04: Weekly security-scan workflow (`.github/workflows/security-scan.yml`) running Bandit (SAST, SARIF output) and `pip-audit --strict --desc on` against the package on a Monday-06:00-UTC cron plus `workflow_dispatch`. Mirrors the established pattern in `juniper-cascor-worker`. Reports upload as a 30-day-retention artifact.
- Track 5B — CI-05: Lockfile update workflow (`.github/workflows/lockfile-update.yml`) that regenerates `requirements.lock` via `uv pip compile pyproject.toml --extra dev --upgrade` whenever Dependabot pushes to `dependabot/pip/**`, and commits the result back. Uses `CROSS_REPO_DISPATCH_TOKEN` so the push re-triggers CI. Mirrors the pattern in `juniper-canopy`, `juniper-data`, and `juniper-cascor`. Workflow is dormant until the first Dependabot push — `juniper-cascor-client` does not currently ship a `requirements.lock`, and the first run will create one.
- Serena code agent integration configuration (`.serena/project.yml`)
- New `juniper_cascor_client/constants.py` module centralizing wire-protocol identifiers (`API_KEY_*`, `API_VERSION_*`), the full set of REST `ENDPOINT_*` paths, WebSocket `WS_*_PATH` constants, `DEFAULT_*` constructor defaults, `MSG_TYPE_*` discriminators bit-identical to the cascor server's `MessageType` enum, and scenario/fake-client defaults.
- `tests/test_retry_policy.py`: new regression suite asserting that the retryable-status list covers 429/502/503/504 in both directions (canonical transients retried, non-transient 4xx/5xx not) and that the `Retry` adapter mounted on the session reflects these constants end-to-end.

### Changed

- `client.py`, `ws_client.py`, `testing/fake_client.py`, and `testing/scenarios.py` now import from `juniper_cascor_client.constants` instead of embedding inline literals (~200 replacements total across REST + WebSocket + testing utilities).
- `MSG_TYPE_*` values are guaranteed to remain bit-identical to the `juniper-cascor` server's `MessageType(StrEnum)` and to the matching constants in `juniper-cascor-worker` — verified by Wave 5 cross-repo alignment checks.
- `AGENTS.md` gained a new "Constants" section documenting the categories, server alignment, and contribution rules.
- **XREPO-02 / CC-02 (Phase 4B)**: `RETRYABLE_STATUS_CODES` now includes 429 (Too Many Requests) and 503 (Service Unavailable) in addition to the existing 502/504. 503 is the canonical transient error emitted by the cascor service during restart / deploy; prior behavior surfaced deploy windows as hard failures at the caller. 429 is retried so clients back off cleanly when the server applies rate limits.

### Notes

- No public API changes; constructor signatures, method behavior, and exception types are unchanged.
- All 223 existing tests pass without modification; pre-commit (22 hooks) is clean.

## [0.3.0] - 2026-03-30

### Added

- `list_workers()`, `get_worker()`, `get_worker_stats()` client methods for remote worker monitoring
- `list_snapshots()`, `get_snapshot()`, `save_snapshot()`, `load_snapshot()` client methods for snapshot management
- `get_dataset_data()` client method for dataset array retrieval (`GET /v1/dataset/data`)
- `generate_dataset_inputs()` and `generate_dataset_targets()` functions in scenarios for synthetic dataset creation
- FakeCascorClient support for worker, snapshot, and dataset data methods with scenario-driven behavior
- Comprehensive AGENTS.md with architecture, directory layout, CI/CD, linting, and test documentation

### Fixed

- Aligned FakeCascorClient response format with real cascor `ResponseEnvelope` (`_success_envelope()` wrapping, nested `state_machine/monitor/training_state` structure, bare list for metrics history, flat param dict)

### Changed

- Bumped github/codeql-action from 4.33.0 to 4.34.1 (Dependabot)
- Bumped actions/cache from 5.0.3 to 5.0.4 (Dependabot)
- Bumped github/codeql-action from 4.34.1 to 4.35.1 (Dependabot)

## [0.2.0] - 2026-03-21

### Added

- `update_params()` client method for runtime training parameter updates (`PATCH /v1/training/params`)
- `_patch()` helper method and `PATCH` in `ALLOWED_METHODS` set on `JuniperCascorClient`
- FakeCascorClient `update_params()` with scenario-aware state updates
- Tests for `update_params()` on both real client (responses mock) and fake client
- FakeCascorClient and FakeCascorTrainingStream testing submodule (`juniper_cascor_client.testing`)
- `JUNIPER_CASCOR_API_KEY` environment variable fallback for API key
- Cross-repo CI dispatch to juniper-canopy on push to main
- Dependabot configuration for automated dependency updates (weekly)
- CODEOWNERS file for PR review routing
- SOPS config (`.sops.yaml`) and `.env.example` for secrets management
- CHANGELOG.md following Keep a Changelog format
- Documentation suite: DOCUMENTATION_OVERVIEW.md, QUICK_START.md, REFERENCE.md
- Developer cheatsheet (`docs/DEVELOPER_CHEATSHEET.md`)
- AGENTS.md with thread handoff and worktree procedures
- Pre-commit hooks configuration with markdownlint, shellcheck, flake8, bandit, yamllint
- Ecosystem compatibility matrix in README

### Fixed

- Aligned FakeCascorClient decision boundary format with real API (`grid_x`/`grid_y` as 2D meshgrid arrays, integer argmax class indices instead of 1D arrays with continuous sigmoid values)
- Incorrect file references in AGENTS.md key files table

### Changed

- SHA-pinned all GitHub Actions to immutable commit hashes
- Expanded `.gitignore` to cover all `.env` variants and `.env.secrets`
- Set line length to 512 for all linters (black, isort, flake8) per Juniper ecosystem standard
- Removed py314 from black target versions
- Propagated V2 worktree cleanup procedure (CWD-trap bug fix)
- Bumped actions/checkout from 4 to 6 (Dependabot)
- Bumped actions/setup-python from 5 to 6 (Dependabot)
- Bumped actions/upload-artifact from 4 to 6 (Dependabot)
- Bumped actions/cache from 4.2.3 to 5.0.3 (Dependabot)
- Bumped github/codeql-action from 3.28.0 to 4.33.0 (Dependabot)

## [0.1.0] - 2026-02-22

### Added

- Initial release of `juniper-cascor-client`
- `CascorClient` class with REST API coverage for juniper-cascor
- `CascorTrainingStream` WebSocket client for real-time training monitoring
- `CascorClientError` exception hierarchy
- Type annotations with `py.typed` marker
- Unit test suite with 80%+ coverage
- CI/CD pipeline with GitHub Actions
- PyPI and TestPyPI trusted publishing
- README with API documentation and examples
- Ecosystem compatibility matrix
- AGENTS.md with thread handoff and worktree procedures

[Unreleased]: https://github.com/pcalnon/juniper-cascor-client/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/pcalnon/juniper-cascor-client/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/pcalnon/juniper-cascor-client/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/pcalnon/juniper-cascor-client/releases/tag/v0.1.0
