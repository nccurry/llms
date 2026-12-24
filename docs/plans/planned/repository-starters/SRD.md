# Repository starter requirements

## Purpose

A contributor should be able to make a first change without reverse engineering CI. A maintainer should be able to fix one weak practice while preserving existing product behavior.

## Scope

Deliver four complete examples under `templates/repositories/{go,rust,csharp,godot-csharp}/`, an index, and a short adoption guide. Support Linux x64 and Windows x64 development plus Linux x64 devcontainers. Godot's required export target is Linux x64. Native Windows exercises the editor's headless project path.

Exclude changes to other repositories, hosted services, publication, deployment, a generator, and any dependence on a particular organization. Do not embed private source, names, runner labels, endpoints, local paths or credentials in examples or evidence.

## Current System And Prerequisites

At `origin/main` revision `8877c88` on 2026-12-24, the [template catalog](../../../../templates/README.md) describes inert instruction files. The [host Taskfile](../../../../Taskfile.yml) and [bootstrap](../../../../bootstrap.sh) serve this repository. Copies must work without them. Recheck those boundaries against the integration revision before delivery.

@nccurry owns acceptance for each platform. Before P1, verify a clean Linux host and Windows host can run the documented starting shell, Git and download client. Before P2, verify Docker and the Dev Container CLI work on an isolated Linux runner. Check availability of a disposable GitHub project and GitLab CI Lint access before provider checks. Missing access blocks only the corresponding proof. Local validation can proceed.

## Requirements

| ID | Priority | Requirement | Check |
| --- | --- | --- | --- |
| REQ-001 | Must | Copy and rename any one starter with dotfiles, without shared paths or symlink support. | FIX-001 builds the renamed application after the source disappears. |
| REQ-002 | Must | Both bootstrap entry points verify installations, recover from interruption and support repeat setup. | FIX-002 succeeds twice and rejects corrupted inputs before execution. |
| REQ-003 | Must | All four copies expose the common Task commands and honor pinned SDKs, tools and package locks. Live audits distinguish unavailable data from a clean result. | FIX-003 compares commands, verifies SDK recovery and detects lockfile drift without rewriting tracked files. |
| REQ-004 | Must | Required formatting, analysis, build, unit, documentation and script checks catch real failures and preserve the underlying diagnostics. | FIX-004 fails each mutation individually, then passes after restoration. |
| REQ-005 | Must | Exercise the actual application offline in a separate process with bounded execution and isolated user data. | Run FIX-005 or FIX-006 plus FIX-007. The same product check must fail on a known defect and pass after repair. |
| REQ-006 | Must | Each stack measures one meaningful operation and retains reproducible results. | FIX-008 yields samples and environment details from each copy. |
| REQ-007 | Must | Local and GitHub validation run the same checks through Task in the same devcontainer definition. Ship an opt-in GitLab example with a single root include. | FIX-009 compares successful and failing runs and validates the expanded GitLab configuration. |
| REQ-008 | Must | Supply concise human and agent instructions, script guides and a navigable docs tree. | FIX-010 verifies the first edit, compares documented checks with actual behavior and confirms host templates stay inert. |
| REQ-009 | Must | Copies and host stay independent and free of organization-specific configuration. | FIX-001 and FIX-010 verify paths, links, tracked contents, tool discovery and host behavior. |
| REQ-010 | Must | Existing projects can adopt a single practice and grow without replacing their build system. | FIX-011 turns a recurring mistake into an executable check and preserves the existing build. |
| REQ-011 | Must | Setup and ordinary tasks work in linked worktrees. Doctor identifies the current checkout and explains inaccessible Git metadata. | FIX-012 checks native and container paths and a broken pointer. |
| REQ-012 | Must | Two worktrees can build and test concurrently without sharing mutable outputs, profiles or test evidence. | FIX-013 verifies distinct results and unchanged sibling state. |
| REQ-013 | Must | Task exposes applicable build and test worker limits with conservative local defaults and explicit CI settings. | FIX-014 verifies actual tool settings, failure and cancellation. |

## User Experience And Public Surface

Copy the contents into an empty directory, follow the rename checklist, review configuration, then run `./bootstrap.sh` or `.\bootstrap.ps1`. Print a working next command for a fresh shell. The documented fallback may use the installed mise executable by path. No shell profile edits required.

| Commands | Observable behavior |
| --- | --- |
| `task`, `task doctor` | List supported operations or diagnose missing tools without installing them. |
| `task setup`, `task deps:restore`, `task deps:check` | Prepare tools, restore locked inputs or check consistency. A failed check explains the remedy without silently upgrading. |
| `task format`, `task format:check`, `task lint` | Only format rewrites owned source. Lint includes applicable script and workflow checks. |
| `task build`, `task run`, `task test` | Build, launch and run routine tests independently after setup. |
| `task docs:check`, `task check` | Check links and command references. Check combines dependency validation, format verification, lint, build, routine tests and docs. |
| `task test:e2e`, `task ci` | Exercise the built product. CI runs check and E2E and preserves the first failing result. |
| `task bench`, `task deps:audit` | Run measurements and live advisory checks separately. Report unavailable services distinctly from clean results. |

Use `task build BUILD_JOBS=2` and `task test TEST_THREADS=2` where supported. Expose `TEST_HOSTS` for runners with parallel test projects. Explicit Task arguments override environment settings, then repository defaults apply. Reject zero, negative and nonnumeric worker limits before launching workers. Doctor reports effective limits. Background CPU scheduling is an optional extension for heavy workloads. No launcher or machine configuration is required for acceptance.

Successful checks exit zero with concise output. Failures return nonzero. Repository-owned checks name the failed operation, show the relevant diagnostic and give a rerun command or known remedy. Keep full details accessible through native verbose output or a linked report. A required suite with no tests fails. Ignore build products and local caches in Git. Leave intentional dependency updates separate from verification. Extra platform tasks must describe their prerequisites.

## Traceability

| Requirement | Design section | Phase |
| --- | --- | --- |
| REQ-001, REQ-002, REQ-003 | Distribution and setup | P1, P3, P4, P5 |
| REQ-004, REQ-005, REQ-006 | Language choices and scripts | P1, P3, P4, P5 |
| REQ-007 | Provider boundaries | P2, P3, P4, P5 |
| REQ-008, REQ-009 | Documentation and isolation | P1, P3, P4, P5 and P2 for REQ-009 |
| REQ-010 | Adoption by capability | P5 |
| REQ-011, REQ-012, REQ-013 | Concurrent worktrees | P1, P3, P4, P5 and P2 for REQ-011 and REQ-013 |

## Risks And Assumptions

| Risk | Owner | Resolution |
| --- | --- | --- |
| Host tools or credentials make an incomplete example pass | @nccurry | Run FIX-001 and FIX-009 with fresh homes and caches before accepting any copy. |
| Engine, SDK and test adapter versions conflict | @nccurry | Prove import, discovery and export together before building the P4 sample around that combination. |
| A shared fix reaches only one starter | @nccurry | Compare command behavior across four isolated copies in P5 and on later common changes. |
| A CI example exposes privileged access | @nccurry | Inspect expanded permissions and runner boundaries before executing a candidate. Keep publishing and secrets out of sample checks. |
