# GitHub Spec Kit Demo — Constitution

## Core Principles

### I. Spec-First (NON-NEGOTIABLE)
No implementation code is written until `spec.md` (what/why) and `plan.md` +
`tasks.md` (how) exist and are approved by Krist. Every change to behavior
starts as a change to the spec, not a change to code — the spec is the
source of truth for humans and the AI coding agent alike.

### II. Test-First
Core user-facing behavior (save a bookmark, list, search, tag, mark
read/archived) has at least one automated test before being considered
done. Red-Green-Refactor where practical; this is a demo, not a
zero-coverage prototype.

### III. Security by Default (Shift-Left)
Every change ships through the same 8-stage DevSecOps pipeline proven on
the first demo project ([[Django DevSecOps CI-CD Demo]]): Lint → Unit Test
→ SAST (Bandit+Semgrep) → Dependency scan (pip-audit) → Secret scan
(Gitleaks) → Build → Container scan (Trivy) → SBOM (Syft). No stage is
skipped to save time, even under the 2026-12-06 deadline — the pipeline
itself is part of what this demo proves.

### IV. Simplicity (YAGNI)
This is a portfolio/teaching demo, not a production SaaS. Single-user or
simple-auth scope only (no OAuth/social login, no team sharing, no browser
extension) unless Krist explicitly asks to extend scope. Prefer the
smallest design that satisfies the spec's acceptance criteria.

### V. Build Once, Promote the Same Artifact
One container image per commit, pushed to `ghcr.io` only after it passes
container-scan + SBOM. dev/uat/prod all deploy that exact same image tag —
never rebuilt per environment.

## Technology & Infra Constraints

- **Stack**: Django (reuses the proven pipeline, Bandit rules, and
  `SECURE_PROXY_SSL_HEADER` / CSRF fixes already battle-tested on the first
  demo) + SQLite for the demo's data store, unless `/speckit.plan` records
  an explicit reason to deviate.
- **Deploy target**: the same Hostinger VPS (`189.31.43.102`) and Caddy
  reverse proxy used by `django-devsecops-demo`, but on **new, non-colliding**
  subdomains, loopback ports, VPS directory, and Docker container/compose
  project names — this repo must never touch that project's dev/uat/prod
  containers or ports.
- **Registry**: `ghcr.io/kraisit74/github-spec-kit-demo`, public visibility
  after first push (no registry credentials needed on the VPS to pull).

## Development Workflow

- GitHub Environments (`dev`, `uat`, `production`) with required reviewers
  on uat/production, same approval-gate pattern as the first demo. Repo
  stays **public** for the duration of the demo (free tier limitation),
  same tracked open item as `django-devsecops-demo`.
- `/speckit.specify` → `/speckit.plan` → `/speckit.tasks` → `/speckit.implement`
  run in order; `/speckit.clarify` is used whenever the spec has a
  `[NEEDS CLARIFICATION]` marker instead of guessing.
- Third-party GitHub Actions pinned by commit SHA, verified against the
  GitHub API before writing into the workflow — never hand-typed.

## Governance

This constitution supersedes ad-hoc practice. Any amendment is made here
first, then propagated to spec/plan/tasks. Complexity beyond what the spec
requires must be justified in `plan.md`'s Complexity Tracking section or
removed.

**Version**: 1.0.0 | **Ratified**: 2026-12-04 | **Last Amended**: 2026-12-04
