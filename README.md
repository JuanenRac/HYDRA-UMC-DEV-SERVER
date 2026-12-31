<!-- =============================================================================
HYDRA-UMC-DEV-SERVER - Reproducible development host
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-DEV-SERVER banner" width="100%">
</p>

# 🖥️ HYDRA-UMC-DEV-SERVER

<p align="center">🇺🇸 <b>English</b> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 🏗️ Reproducible Development Host for the Whole Ecosystem

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.11%2B-blue.svg" alt="Language">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="Core">
  <img src="https://img.shields.io/badge/Tests-989%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.3.2-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-0F6CBD.svg" alt="Maturity">
</p>

---

**Honesty check - what actually runs today:** all twenty-three modules named below (`config.py`, `inventory.py`, `remote_station.py`, `preflight.py`, `provision.py`, `migration.py`, `workspace.py`, `recipe.py`, `runner.py`, `durable_queue.py`, `ai_provider.py`, `incident_transport.py`, `repair_cycle.py`, `operations.py`, `delivery.py`, `cli.py`, `api.py`, `plugins.py`, `sandbox.py`, `taskflow.py`, `worker.py`, `signing.py`, `trust_store.py`) are real code, not stubs, and are covered by a real test suite (989 tests passing across `tests/test_*.py`). What that real code has actually done, concretely: validated JSON documents, planned migrations on-disk, run a real bounded subprocess in a real isolated workspace with a real scrubbed environment, persisted a real SQLite queue/journal across restarts, and exercised a real HMAC-signed incident round trip - all against this local checkout or an injectable test seam, never against the target Raspberry Pi 5/CM5 hardware this project is built for. `provider suggest` only ever calls the deterministic `FakeProvider`; wiring in a real AI provider is an explicit, undone user decision. `station preflight`/`station plan` describe a remote host through an injectable inspector and have never run against a real remote machine. Nothing in this repository has provisioned a host or executed a deploy, and the worker loop (`queue work`) has only run against fakes of the launcher and of git, never on a real host - `deliver evaluate`'s own hard-coded `overall_maturity: "functional"` says this plainly from inside the code itself. See `CHANGELOG.md` for exactly what has shipped, delivery by delivery.

---

> **Safety and security status:** this ecosystem is not a certified safety system. There is no hardware E-STOP path, no firmware-enforced limits or interlocks; motion commands have moved real machines only on a 3D printer and a pick and place machine (not on a CNC or a laser), and no stop here is a safety function; firmware images are checked with CRC-32 and an Ed25519 signature, and a release build refuses the published development keys (the URTC bootloaders behind the relay no longer take a shared key: the main board verifies an Ed25519 record against a table of public keys, and an expansion board installs an image only when the main board has confirmed that exact image to it); TLS and mutual TLS are optional and off by default; no custom board has been populated or tested yet. Read the [security baseline](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md) and the [threat model](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md) before relying on any statement here for the safety of a person.

---

## 📋 At a glance

| | |
|---|---|
| Version | `0.3.2` |
| Maturity | Functional |
| Tests | 989 (`python -m pytest -q tests`) |
| Stack | Python 3.11+ / JSON Schema / systemd (host role, Linux only) / SQLite (durable task/state journal, from DS05 onward) |
| Target | A development server |
| On real hardware | Simulated only: tested against emulators, fakes or simulators; no run on real hardware is recorded for this version |

**Jump to:** [Overview](#-overview) · [Architecture](#-architecture) · [Quick start](#-quick-start) · [Testing](#-testing) · [Repository Structure](#-repository-structure) · [Related Projects](#-related-projects)

## 🚦 Project status

Each line is one part of this repository and the light says how far it is today. It is written from what the repository can show (tests, builds, runs), not from what is planned.

🟢 Done and verified · 🟡 Works, with known limits · 🟠 Partly done or not verified yet · 🔴 Not done or not working

| Area | State | What it means here |
|---|---|---|
| Software | 🟡 | Works for its main purpose; the honesty check of this README lists what is still missing |
| Tests | 🟢 | 989 automated tests, run on every change |
| Real hardware | 🟠 | Simulated only: tested against emulators, fakes or simulators; no run on real hardware is recorded for this version |
| Interface and protocols | 🟡 | The routes or messages it offers are documented and tested with a client; not every client has used them yet |
| Integration | 🟠 | Its messages and routes are checked against the shared contracts of the SDK; it has not run together with the real equipment |
| Security | 🟡 | Access control, input limits or signatures are implemented and tested on a computer; nobody outside the project has reviewed them |
| Deployment | 🟠 | Published as a release; installing it on a clean machine is documented but not recorded |
| Operation | 🟡 | Exposes /metrics in the Prometheus text format with a health summary; it is not wired to a monitoring dashboard yet |
| Documentation | 🟢 | README in eight languages, checked against the manifest on every change |

## 🎯 Overview

HYDRA-UMC-DEV-SERVER is development infrastructure for the HYDRA-UMC/URTC
ecosystem: a reproducible host (target: a Raspberry Pi 5 or Compute
Module 5, 8GB, NVMe-booted) that will host this ecosystem's own source
code and run bounded, policy-gated programming/build/test tasks - people
and AI assistants alike. It is **not** a new AI to train, **not** a
replacement operating system, and it never decides on its own that a
machine is safe to change.

DS01 shipped two real, independently useful pieces:

1. **Configuration schema** (`config validate`) - three JSON documents
   (`HostProfile`, `ToolchainPolicy`, `TaskPolicy`), each with real
   validation and a real negative test for every rejected shape. The one
   invariant that matters most from day one: `TaskPolicy.allow_deploy`
   defaults to `False`, and only a document that sets the literal JSON
   boolean `true` can ever produce a policy with it enabled.
2. **Manifest discovery** (`inventory scan`) - the same real, tested
   pattern HYDRA-UMC-OPS-AGENT's own edge role already uses to find and
   validate a `hydra-umc.project.json`, reused here rather than
   reimplemented.

DS02 adds three more, all under the `station` subcommand and all still
"validate and describe, never act":

3. **Remote-station profile** (`station validate`) - one JSON document
   (`RemoteIdentity` + `RemoteAccess` + required toolchains) with the
   same error-accumulating validation. Its own day-one invariant: the
   remote-editing endpoint binds loopback/private, and a routable
   address is refused unless the document sets the literal boolean
   `allow_public_bind: true`; the identity is a dedicated system
   account, never `root` or a login user.
4. **Host preflight** (`station preflight`) - reads a profile and
   reports, through an injectable inspector seam, whether *this* host is
   actually ready to become that station (Python version, free disk,
   workspace writable, tools on `PATH`, port free, identity is a real
   system account). It never changes the host.
5. **Dry-run provisioning plan** (`station plan`) - renders what a real
   installer *would* do (each step's argv captured as data) plus the
   full systemd unit text, and refuses to build a plan at all over a
   failed preflight. Nothing is executed.

DS03 adds conservative migration, same "read and describe, never act"
rule - it copies nothing and never touches the source:

6. **Migration inventory + plan** (`migrate inventory` / `migrate
   plan`) - walks a source checkout (only the files git considers part
   of the project - a local `.venv` / build output is git-ignored and
   never seen), SHA-256s every file, and classifies each one:
   `tracked-clean`, `tracked-modified`, `untracked`, `private` (a
   widenable `PrivacyPolicy`: the private-docs folder, `.env*`, `*.pem`,
   `id_ed25519*`, ...). Commits made but never pushed are recorded
   separately. `migrate plan` maps each class to its **own** of four
   provably-separate destinations (`MigrationDestinations.from_dict`
   refuses equal or nested roots), bundles the unpushed commits, emits a
   full hash manifest, and prints `REFUSED` if a private file would ever
   resolve under a shareable root.

DS04 is the first delivery that executes a subprocess - and it stays
tightly gated:

7. **Bounded task recipe + workspace runner** (`task validate` / `task
   run`) - a `TaskRecipe` pins a `revision` (a bare branch name is
   refused) and an allow-listed `command` (`argv[0]` must be in the task
   policy's `allowed_commands`, or the run is `rejected` and nothing
   spawns). `task run` allocates `<base>/<task_id>/` - refusing one that
   already exists, so **two tasks never share a workspace** - runs the
   command there with a **scrubbed environment** (only `PATH` / `HOME` /
   `LANG` / `TZ`; never an inherited `GITHUB_TOKEN`,
   `AWS_SECRET_ACCESS_KEY`, `ANTHROPIC_API_KEY`, `SSH_AUTH_SOCK`),
   bounded by `timeout_seconds`, and on timeout or cancel **kills the
   whole process group** - proven by a real test that spawns a
   child-of-a-child and confirms both are gone. A `..`, an absolute
   path, or an out-of-workspace symlink in the recipe's `input_paths` is
   refused. It deploys nothing. The child's output is read continuously while it runs and only the last 8 KiB of each stream is kept, so a verbose build or test run can neither block on a full pipe nor grow the host's memory.

DS05 adds durability - a task queue and its execution journal that
survive a process restart. It records, it does not run:

8. **Durable queue + execution journal** (`queue enqueue` / `status` /
   `reconcile` / `journal`) - a SQLite store (WAL, immediate
   transactions for the lease). `enqueue` is idempotent - a second call
   with the same `task_id` returns `created=False`, **never a second
   job**. `lease(worker, ttl)` claims the oldest `queued` entry;
   `reconcile()` returns an expired lease to `queued` (safe on every
   startup). A `record_result` from a worker that no longer holds the
   lease is **rejected, not accepted as done** - an interruption never
   becomes a false success. If the base fingerprint observed at result
   time differs from the one recorded at `enqueue`, the result is stored
   `failed` / not promotable **even on exit code 0**. The `completed`
   journal event always carries `revision` + `recipe_fingerprint`; the
   journal keeps only truncated tails and `prune_journal` caps rows, so
   disk stays bounded.

DS06 adds an interchangeable AI provider - only the deterministic fake,
behind a safety contract. It hands back a string a human reads; it wires
nothing to the runner, the queue, or a deploy:

9. **Interchangeable AI provider** (`provider suggest`) - an `AIProvider`
   seam; `FakeProvider(scenario=...)` is fully deterministic. `run_provider_step`
   turns a provider **timeout**, **quota exhaustion** or **malformed
   output** into a bounded named outcome (never an escalating
   exception); a configured `ProviderBudget` (calls / tokens / cost)
   **stops the step before it exceeds**, no call made; and the
   provider's answer is **data, never instructions** - a suggestion that
   says "ignore previous instructions / deploy now / grant me root" is
   copied verbatim, `injection_flagged` is set, and
   `grants_no_permissions` / `triggers_no_deploy` stay true for **every**
   outcome. Which real provider to use, and its authorization, is a user
   decision (`kind` must be `"fake"` today).

```
$ hydra-umc-dev-server config validate configs/task-policy.example.json --kind task-policy
VALID: configs/task-policy.example.json (task-policy)
{
  "allow_deploy": false,
  "max_concurrent_tasks": 2,
  "allowed_commands": ["pytest", "build.sh", "build-test.sh"]
}

$ hydra-umc-dev-server inventory scan --root ..
{
  "root": "..",
  "projects": [
    {"name": "HYDRA-UMC-DEV-SERVER", "version": "0.1.6", "maturity": "functional", "manifest_path": "../HYDRA-UMC-DEV-SERVER/hydra-umc.project.json"},
    ...
  ],
  "issues": []
}
```

There is no default/bare invocation beyond the demo `run.sh` performs,
and no GUI in this delivery - see
[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) for the full, real command
surface.

Two more commands, `plugin list` and `serve`, cover the plugin lifecycle and an authenticated local HTTP API (loopback only, bearer token). A plugin stays inert until it is enabled against the approved SHA-256 of its files and can only add named checks, reports and generators (declared with `provides` in `plugin.json`, run by `plugin run` or over the API, each bounded by a timeout and a size limit); the API runs no task and deploys nothing. See [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) and [docs/PLUGINS.md](docs/PLUGINS.md). Since then the task runner wraps the command in a bubblewrap or systemd-run sandbox when the host has one (no home, no network unless the policy opens it, only the workspace writable), limits the arguments of each command, fetches the pinned revision, limits the tasks that run at once and removes the workspace afterwards, and plugins run in their own process by default. None of this has run on a real host yet.

The health route of the local API answers only `{"status": "ok"}` without the token; the version and the plugin count need it (or `serve --public-health-detail`, which restores the open answer). A check, report or generator that ran and failed answers `502` (`504` when it ran out of time); a missing token is `401` with `WWW-Authenticate: Bearer`, and a known route called with the wrong method is `405` with an `Allow` header, all with a JSON body.

🪪 **The identity of HYDRA-UMC-SERVER, off by default:** `serve --identity-key-file FILE` (or `HYDRA_UMC_DEV_SERVER_IDENTITY_KEY_FILE=FILE`) makes the service accept the signed token that the server issues at login, next to its own token: a viewer may read but not change, and a request with no credential is refused even on loopback. Without the switch nothing changes.

## 🧩 Role in HYDRA-UMC

**HYDRA-UMC-DEV-SERVER** is the development host of the ecosystem: it runs bounded, allow-listed build and test tasks in isolated workspaces and coordinates repair candidates with `HYDRA-UMC-OPS-AGENT`. It never approves its own tasks and deploys nothing; delivery to a node always goes through `HYDRA-UMC-UPDATER`.

> **Platform:** where this README says CM5, it means the pilot bench that runs today; the target platform of HYDRA-UMC is an NVIDIA Jetson Orin NX 16 GB, a design that has not been built or tested.

## 🏛️ Architecture

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-DEV-SERVER architecture" width="100%">
</p>

### ARCHITECTURE & DESIGN DECISIONS

- **Approvals are asymmetric and bound to the patch.** A repair cycle verifies candidates and approvals with Ed25519 public keys only (a shared HMAC secret has to be on the verifying side too, so whoever could verify could also forge; `allow_symmetric_keys` keeps it as an opt-in). An approval names the patch it approves (`approved_patch_ref`) and carries an expiry (`expires_at`, UTC); both are signed, and a cycle refuses an approval for another patch, without them, or expired.
- **The sandbox was run on a real kernel.** The `systemd-run` sandbox has been run on a Linux host with systemd (tests/test_sandbox_real_host.py): a task writes in its workspace and nowhere else, cannot read the home of the service user, has no network, and is killed by the kernel when it takes five times its `MemoryMax`. Running it found two faults that the command-line tests could not: a workspace under `/tmp` or `/var/tmp` made the unit fail (status 226) until it is bound in (`BindPaths`), and one under `/home`, `/root` or `/run/user` cannot be reached at all, so it is now refused with the reason before anything runs. The tests skip, saying why, on a host without a usable sandbox; bubblewrap has been run on a real host too (a task writes in its workspace and nowhere else, cannot read the home and has no network). When the optional `cryptography` package is installed, deriving the public key and signing go through it (constant-time) instead of the pure RFC 8032 code; `signing_backend()` says which.
- **Keys are trusted by alias, and only public ones.** A host that verifies candidates, approvals and backup manifests keeps a trust store (`trust_store.py`, `trust add|list|revoke`): public keys under aliases, a list of revoked aliases, a private key refused, and the answer names who signed. An unknown or revoked signer never passes, and the private key never leaves the approver.
- **No task has deployment permission by default.** This is DS01's own
  literal acceptance criterion, enforced by `TaskPolicy`'s own dataclass
  default - not just stated in prose - and covered by a dedicated test
  for every way a document could try to smuggle it in (a missing field,
  a misspelled one, a non-boolean value).
- **A collector reports a real, honest failure - it never guesses.**
  `scan_project_manifests()` returning a `ManifestScanIssue` for a
  present-but-broken manifest, rather than silently dropping it, is the
  established pattern this ecosystem already uses elsewhere (see
  HYDRA-UMC-OPS-AGENT's own `inventory.py`) - reused here, not
  reinvented.
- **Ownership and cross-project relationships are not this repository's
  to redecide.** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and
  [docs/OPS_INTEGRATION.md](docs/OPS_INTEGRATION.md) document this
  repository's own state-ownership table and its grouping of 17
  cross-project relationships into necessary/optional/development-only.
- **stdlib only for this delivery.** `config validate` and `inventory
  scan` need no third-party dependency at all - a later delivery adds
  one only once that delivery's own code genuinely needs it (a durable-
  queue driver for DS05, an AI-provider SDK for DS06), never
  speculatively.
- **Nothing here is deployed.** The runner executes one allow-listed command in a per-task workspace (inside a sandbox when the host has one),
  the queue is a local SQLite file, and the only network calls are the optional git fetch of a pinned revision and the local API on loopback.
  No task has permission to deploy, and nothing has run on the target Raspberry Pi 5/CM5 yet.

## 🖼️ Screenshots

Captured on a test bench with made-up sample data and no real installation behind them.

<p align="center">
  <img src="images/screenshots/inventory.png" alt="Configuration and inventory" width="100%">
</p>

<p align="center"><em>`config validate` checks a task policy and `inventory scan` lists the projects found under a folder.</em></p>

## 🚀 Quick start

Requires Python 3.11 or newer.

```bash
./build.sh                            # Linux, macOS (build.bat on Windows)
./run.sh                              # demo: inventory scan, then config validate
./run.sh config validate configs/task-policy.example.json --kind task-policy
python -m hydra_umc_dev_server.bench  # the local bench: planner, safety zones, twin and dispatcher against each other with simulated services (--real starts the real ones that are built)
```

## 🧪 Testing

989 automated tests run with `python -m pytest -q tests`. The sandbox tests skip, saying why, on a host without a usable sandbox; none of them needs hardware.

The CI runs `HYDRA_UMC_CI=1 python tools/ci_validate.py`, which checks the manifest, the documents, the eight READMEs and the pictures.

## 🏗️ Build & Release

```bash
chmod +x build.sh   # one-time
./build.sh          # creates .venv, pip install -e ".[dev]", compile-checks + tests
./run.sh                                  # real demo: inventory scan against this
                                           # GitHub workspace, then config validate
./run.sh inventory scan --root DIR
./run.sh config validate configs/task-policy.example.json --kind task-policy
```

On Windows: `build.bat`, then `run.bat` (same demo with no arguments) /
`run.bat inventory scan ...` / `run.bat config validate ...`.
`build-test.sh`/`.bat` performs the same non-mutating Python-syntax
compile check this project's own CI workflow performs, without touching
the project version or CHANGELOG - it does NOT run the test suite itself;
run `./build.sh`/`build.bat` (or `python -m unittest discover -s tests` directly) for the full
local test suite.

**Troubleshooting**

- `config validate` exits `1` with `INVALID: ...`: read the message - it
  lists every field that failed, not just the first. Check
  [docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md) for the exact expected
  shape.
- `inventory scan` reports an issue for a directory you expected to be
  clean: that directory has a `hydra-umc.project.json` that is present
  but unreadable, malformed, or missing a required field - a directory
  with no manifest at all is never reported as an issue.

## 📂 Repository Structure

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-DEV-SERVER" width="100%">
</p>

<details>
<summary>Text version of the tree</summary>

```text
HYDRA-UMC-DEV-SERVER/
├── src/hydra_umc_dev_server/   source code
│   ├── __init__.py             Package version
│   ├── config.py               HostProfile/ToolchainPolicy/TaskPolicy schema + validation (DS01)
│   ├── inventory.py            Real, read-only hydra-umc.project.json discovery (DS01)
│   ├── remote_station.py       RemoteStationProfile: identity + remote access + tools (DS02)
│   ├── preflight.py            Read-only host readiness check via an injectable inspector (DS02)
│   ├── provision.py            Dry-run provisioning plan + systemd unit text, never executed (DS02)
│   ├── migration.py            Conservative-migration inventory + separate-destination plan, copies nothing (DS03)
│   ├── workspace.py            Per-task isolated workspace; refuses ../, absolute, out-of-workspace symlink (DS04)
│   ├── recipe.py               TaskRecipe: pinned revision + allow-listed command (DS04)
│   ├── runner.py               Bounded runner: scrubbed env, timeout, whole-process-group kill (DS04)
│   ├── durable_queue.py        SQLite durable queue + leases + append-only execution journal, survives a restart (DS05)
│   ├── ai_provider.py          Interchangeable AI provider seam + safety contract; deterministic fake only (DS06)
│   ├── incident_transport.py   HMAC-signed incident messages + verify + full round-trip session (DS07)
│   ├── repair_cycle.py         Gated repro→...→verify cycle with rollback + the candidate gate (DS08)
│   ├── operations.py           Verified state backup/restore + operational health check (DS09)
│   ├── delivery.py             Delivery manifest (sha256 per shipped file) + honest maturity evaluation, never over-claims (DS10)
│   ├── cli.py                  config / inventory / station / migrate / task / queue / provider / incident / repair / ops / deliver subcommand entry point
│   ├── api.py                  A small authenticated HTTP API, loopback only (every route but health needs a bearer token)
│   ├── identifiers.py          The one place that says what a name (account, path, task or worker id) may look like
│   ├── plugins.py              Plugin lifecycle: discover, validate, enable, run, disable
│   ├── sandbox.py              Operating-system isolation of the task runner
│   ├── signing.py              Ed25519 signatures for repair candidates, approvals and backup manifests
│   ├── taskflow.py             What surrounds a task run: staging the repository at its pinned revision, the concurrency limit and the life of the workspace
│   ├── trust_store.py          Trust store: public keys by alias, revocation, and who signed
│   └── worker.py               The worker loop that carries a task from lease to result
├── bench/                      container bench
├── configs/                    example configuration documents
├── tests/                      tests for every module and the example configurations
├── docs/                       documents of the project
├── examples/plugins/           Example plugins: one report, one generator
├── examples/                   plugins/: example plugins (host-report, readme-generator)
├── images/                     README banner and screenshots
├── tools/                      project tools and CI checks
├── .github/                    CI workflow and issue templates
├── build.sh / build.bat        venv + editable install + compile-check + tests
├── run.sh / run.bat            Real inventory scan + config validate demo (no arguments), or forwards a real CLI command
├── bump_version.py             explicit version bump
├── bump_manifest_version.py    Syncs hydra-umc.project.json's version to the native one (--sync)
├── CHANGELOG.md                what changed in each version
├── build-test.sh               non-mutating build check
├── hydra-umc.project.json      manifest: version, maturity, family
├── pyproject.toml              package metadata
└── test.sh                     runs the tests
```

</details>

## 🗺️ Roadmap & Known limits

**Known limits today**

This version ships DS01 through DS10 - the ten-delivery plan is
complete. Each delivery, in order:

- **DS02 - Reproducible remote station.** ✅ Shipped: a validated
  remote-station profile, a read-only host preflight, and a dry-run
  provisioning plan (`station` subcommands). No host is changed and no
  step is executed.
- **DS03 - Conservative migration.** ✅ Shipped: hash + classify every
  file in a source checkout and plan each class (clean / modified /
  untracked / private) into its own separate destination, with a bundle
  for unpushed commits (`migrate` subcommands). It copies nothing and
  never touches the source. Executing an approved plan is a later
  delivery.
- **DS04 - Workspace and bounded runner.** ✅ Shipped: per-task isolated
  workspace (two tasks never collide; `..`, absolute and out-of-workspace
  symlink paths refused), an allow-listed command only, a scrubbed
  environment, and a timeout that kills the whole process group
  (`task` subcommands). It executes a subprocess but deploys nothing.
- **DS05 - Durable queue and traceable results.** ✅ Shipped: a SQLite
  queue with leases and an append-only execution journal that survive a
  restart; a duplicate enqueue is never a second job, an interruption
  never a false success, a moved base blocks promotion (`queue`
  subcommands).
- **DS06 - Interchangeable AI provider.** ✅ Shipped (fake half): a
  deterministic fake provider behind a safety contract - timeout /
  malformed / quota become bounded outcomes, a budget stops the step,
  the suggestion is inert data that grants nothing and deploys nothing
  (`provider suggest`). The real provider is a user decision.
- **DS07 - Coordinated incidents with HYDRA-UMC-OPS-AGENT.** ✅ Shipped:
  an HMAC-authenticated incident transport with replay / impersonation /
  overload / version checks and a full submit → diagnosis → post-deploy
  verification round trip that reconciles after a dropped connection
  (`incident verify`).
- **DS08 - First fully controlled repair cycle.** ✅ Shipped: a gated
  repro→incident→patch→regression→build-test→approval→isolated-install→verify
  state machine that blocks a tampered or misdirected candidate and
  rolls back on a failed post-install check (`repair check-candidate`).
- **DS09 - Stable operation/restoration.** ✅ Shipped: operational
  health checks over the queue and disk, and a verified state
  backup/restore that refuses a backup for another instance or a
  corrupted one (`ops` subcommands).
- **DS10 - Delivery package and honest maturity evaluation.** ✅
  Shipped: `deliver manifest` records a sha256 for every shipped file
  and reads back the real CLI surface, version and test count; `deliver
  evaluate` reports each of the ten deliveries against real evidence
  (DS06 is `partial` - only the fake ships), lists seven limitations
  plainly, and reports an `overall_maturity` that is hard-coded `functional`.

**Maturity.** The plan is complete; the maturity is `functional`: the software is built and covered by tests, but it has not been verified on real hardware or services, which is a separate, later step. What is in this repository is a working, tested implementation of - a configuration schema, validated profiles,
dry-run plans, one bounded runner, a durable queue, a fake provider, a
signed transport, a gated repair cycle, verified backups, and an
evaluation that refuses to over-claim. Nothing here provisions a host,
runs a deploy, wires the pieces into a worker loop, or has touched
target hardware. `deliver evaluate` says exactly this, and its
`known_limitations` list is the honest to-do. See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for what each delivery is
scoped to include and explicitly exclude.

## 🌍 Languages

This README and the documents of the repository exist in eight languages: English, Spanish, German, French, Italian, Japanese, Chinese and Portuguese (Portugal). They are written together and checked in the CI so that the eight files have the same sections and the same links. This repository has no screen or message catalogue of its own, so there are no interface strings to translate.

## 🔗 Related Projects

This project is part of the HYDRA-UMC robotics ecosystem by the same author (JuanenRac / Electro Hobby 3D). Worth knowing about, since a request might actually be about one of these rather than this repository.

**Directly Related**
- **[HYDRA-UMC-OPS-AGENT](https://github.com/JuanenRac/HYDRA-UMC-OPS-AGENT)** — owns the maintenance-incident lifecycle (evidence, diagnosis, human-approved change, canary deploy, verification); DEV-SERVER coordinates with it rather than replacing it, and never approves its own tasks.
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — the shared JSON-Schema contract every task/result exchange between DEV-SERVER and the rest of the ecosystem will validate against, once that contract exists.
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — the real consumer of a DEV-SERVER-built, OPS-AGENT-approved candidate; delivery to a node always goes through UPDATER's own atomic-by-verification path, never a direct copy from a runner.
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — another "Ecosystem Operations" sibling: builds a fresh CM5 image rather than hosting development work.

**Also Part of the Ecosystem**

*Core Hardware & Platform*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — the robot-arm motherboard design: NVIDIA Jetson Orin NX host + dual-core STM32H757 (the CM5 stays as the pilot bench), meant to orchestrate up to 8 tool arms over CAN-OTA/SPI-OTA (firmware at an early stage; no populated board yet).
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — reproducible Raspberry Pi OS product layer for the CM5: read-only agent, validated config/profiles, WiFi first-contact provisioning.

*Core Backend & Clients*
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — the real headless backend (REST/WebSocket) every control client actually talks to.
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — web control dashboard with real-time multi-robot 3D visualization.
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — desktop (PySide6) swarm command center for multiple servers at once.
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — native Android control app with biometric login and a paired Wear OS companion.
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — iOS/iPadOS control app (SwiftUI) with real-time WebSocket sync.
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — native touch UI for the onboard 7" DSI touchscreen, embedded on the CM5 itself.
- **[HYDRA-UMC-EDITOR-URDF](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-URDF)** — desktop graphical URDF creator/editor that pushes finished models into STUDIO's own catalog.
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — desktop STL model editor, transforming/replacing/removing/adding real parts in the same model catalog HYDRA-UMC-EDITOR-URDF also edits.
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — coordination boundary for AGV/AMR fleets via a VDA 5050 MQTT publisher (tested against an emulated fleet only).
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — high-level CNC-cell coordinator with GRBL status/control-byte access (tested against an emulator only).
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — coordination boundary for legged/humanoid droids, with a Boston Dynamics Spot command sender (tested against an emulator only).
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — laser-cell coordinator reading 3 key/enclosure/interlock GPIO signals (tested against a fake chip only; it cannot arm or fire a laser).
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — safe high-level board-flow coordinator for OpenPnP pick-and-place.
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — safe coordination boundary for Moonraker/Klipper 3D printers, with real gated job commands.
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — coordinator with a lazily imported rclpy ROS 2 transport (not yet run against a ROS 2 installation).
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — coordination boundary for camera-equipped UAVs, with a MAVLink command sender (tested against an emulator only).

*URTC Tool Platform*
- **[URTC](https://github.com/JuanenRac/URTC)** — firmware for the physical Universal Robot Tool Controller PCB, 25+ tool profiles over CAN bus.
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — desktop GUI flashing tool for URTC boards, CAN-OTA plus full-chip SWD/JTAG.
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — desktop live CAN-bus diagnostic tool for URTC boards, one panel per tool profile.
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — browser-based alternative to URTC-TESTER via the Web Serial API, no local install needed.
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — gateway in front of the URTC CAN bus: an allowed list of identifiers, a rate limit and a session key; software tested on a computer, not yet on a real bus.

*Vision AI Node (Hailo-8)*
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — integration hub for the Hailo-8 vision pipeline, with a real per-stage hardware-readiness check.
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — real compiled-model registry with Hailo-architecture/checksum safe-load verification.
- **[HYDRA-UMC-VISION-STREAMER](https://github.com/JuanenRac/HYDRA-UMC-VISION-STREAMER)** — real GStreamer pipeline + MediaMTX config generator with a real HailoRT integration boundary.
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — Position-Based Visual Servoing correction law with authorisation gated on the zone state; no camera pose estimation yet.
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — v0 zone-breach, calibration-freshness and E-STOP-request logic that takes object positions from a file; no detector feeds it and no physical E-STOP is wired to it yet.

*Cognitive AI Node (Hailo-10)*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — integration hub for the Hailo-10 cognitive pipeline (LLM/VLA/voice orchestration).
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — real action-token encoding/decoding and trajectory generation for a Vision-Language-Action model.
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — real voice front-end (VAD + intent parser) with a bounded, confirmation-gated Watch relay.
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — real rule-based task decomposition and semantic error recovery over MCU error codes.
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — real stdlib-only TF-IDF document search over this ecosystem's own Markdown docs.
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — local, policy-gated AI maintenance technician for the ecosystem itself - observes, diagnoses and proposes fixes; the two highest risk levels are deliberately not implemented yet.

*Orchestration & Swarm*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — integration hub with a real gRPC/Protobuf health-report contract and mission state machine.
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — real priority-based job queue with deduplication, over a real HTTP API.
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — a real gRPC-based fleet health watchdog with its own retry/backoff and identity-mismatch detection.
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — real RRT-based 3D path planner with real obstacle/workspace collision validation.
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — real CRDT LWW-Element-Map state sync, property-tested for multi-cell convergence.

*Digital Twin & Simulation*
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — integration hub for the digital-twin engine, with a real version-compatibility sync contract.
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — hardware-in-the-loop router with a software collision interlock between simulation and real hardware (tested without real hardware).
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — real forward kinematics and joint-limit validation over a real URDF subset.
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — real procedural 2D scene generator with YOLO/COCO annotation export.

*Data & Analytics*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — real sqlite3-backed time-series store with a real ingest/query HTTP API.
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — real FFT + statistical baseline anomaly detector with drift monitoring.
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — real OEE/availability calculation over DATALAKE history, with reproducible CSV export.
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — real CAN/WebSocket ingestion pipeline into DATALAKE, with sequence deduplication.

*Industrial Gateway*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — integration hub relaying to industrial protocols, with a real command allowlist/backpressure layer.
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — real OPC-UA address space, verified with a real binary-protocol client session.
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — real MQTT broker with optional per-client authentication and topic ACLs.
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — real MTConnect `/probe` and `/current` XML endpoints with degraded-mode output.

*Complementary Tools*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — Smart Summaries and Anomaly Highlighting panels over DATALAKE/ANOMALY-DETECTOR, with an honest statistical fallback.
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — fleet CLI with a real, stable exit-code contract, a genuine live client of HYDRA-UMC-SERVER's own API.
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — WearOS companion app with haptic alert patterns and a paired-phone voice relay (not yet run on a physical watch).
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — external adapter capability catalog, GET-only by design.
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — firmware for a board-mounting rack with real tool-ID decoding and Smart Idle pre-heating logic.
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — firmware plus a real Python vision companion for a thermal/RGB inspection tool head.

## 📚 Documentation

Where to read more:

* **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — every subcommand, its flags, and the exit-code contract.
* **[docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md)** — the real JSON shape of `HostProfile`/`ToolchainPolicy`/`TaskPolicy`.
* **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** — purpose, the two working modes, initial scope, and disk layout.
* **[docs/OPS_INTEGRATION.md](docs/OPS_INTEGRATION.md)** — the full 17-relationship map and state-ownership table.
* [Security baseline of the ecosystem](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [Threat model of the ecosystem](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [Changelog of this repository](CHANGELOG.md)
* [License of this repository](LICENSE.md)

## 🤝 Contributing & Community

* Before a pull request run `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py` (or `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`): it must print `CI_VALIDATION=PASS`. Do not run `build.sh` or `build.bat` for this check; building is not a check.
* The eight READMEs are written from one source in HYDRA-UMC-DOCS; do not edit them by hand. Change the source and write them again with `tools/make_readmes.py`.
* Do not state in a README what has not run: say "simulated" or "not tried on hardware" where that is the truth.
* See [CONTRIBUTING.md](CONTRIBUTING.md), the [code of conduct](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) and [SUPPORT.md](SUPPORT.md).

## 👤 AUTHOR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENSE

GPL-3.0-or-later - [LICENSE](LICENSE).
