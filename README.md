# GitHub Spec Kit Demo — Personal Bookmark & Reading List Manager

A lightweight, self-hosted clone of Pocket/Raindrop (save a URL, get the
title/description/favicon fetched automatically, tag it, file it in a
collection, track read/archived/favorite state, search). The app itself
is secondary — **this repo exists to demonstrate Spec-Driven Development
(SDD) with [GitHub Spec Kit](https://github.com/github/spec-kit)**, end to
end, including a real deploy through a full DevSecOps pipeline.

## Why this exists

Spec-Driven Development flips the usual order: write a structured
specification first — requirements, user stories, acceptance criteria,
success metrics — get it approved, *then* let an AI coding agent (or a
human) implement against it. The spec is the shared source of truth, not
a Jira ticket nobody rereads once code exists.

This repo is that process made concrete, not just described:

```
.specify/memory/constitution.md          — project principles (written first)
specs/001-bookmark-reading-list/
  ├── spec.md                            — WHAT & WHY (approved before plan.md existed)
  ├── plan.md                            — HOW (tech stack, architecture, constitution-check gate)
  └── tasks.md                           — the task breakdown /implement worked through
```

Read `spec.md` first — it has 4 prioritized user stories, 15 functional
requirements, and measurable success criteria, all written before a line
of application code existed. `plan.md` records the tech choices (Django +
SQLite, chosen to reuse the proven pipeline below) and a constitution
compliance check. `tasks.md` is the phase-by-phase build order, organized
so each user story ships as an independently demoable MVP slice.

This project was scaffolded with Spec Kit's `specify` CLI using its
**native Hermes Agent integration** (`specify init --integration hermes`)
— Spec Kit recognizes Hermes directly as a coding agent, same as it does
Claude Code or GitHub Copilot.

## The app, briefly

- Paste a URL → saved immediately, enriched with title/description/favicon
  fetched server-side (timeout-guarded, never blocks the save)
- Tag it, file it in a collection (folder)
- Mark read/unread, archive, star as favorite
- Search + filter, combinable (tag + collection + read-state + free text)
- Single-user (one owner account), login required for every operation

## The DevSecOps pipeline

Ported from [`django-devsecops-demo`](https://github.com/kraisit74/django-devsecops-demo)
(a companion repo, same author) — same 8 shift-left stages, re-pointed at
this repo's image and deploy targets:

| Stage | Tool | Catches |
|---|---|---|
| Lint & format | flake8, black | Style drift, obvious bugs |
| Unit tests | pytest / pytest-django | Functional regressions (21 tests, one per acceptance scenario) |
| SAST | Bandit | Hardcoded secrets, unsafe patterns in our own code |
| Dependency scan | pip-audit | Known CVEs in third-party packages |
| Secret scan | Gitleaks | Committed API keys/passwords, including in diff history |
| Build | Docker Buildx | Produces the one artifact everything downstream scans/ships |
| Container scan | Trivy | CVEs in OS packages / base image layers |
| SBOM | Syft (CycloneDX) | Auditable package inventory for post-release review |

Then **build once, promote the same artifact**: the image that passes
container-scan + SBOM is pushed to `ghcr.io` once, and `dev`/`uat`/
`production` all deploy that exact same tag — nobody rebuilds further
down the chain. `uat` and `production` sit behind a GitHub Environment
"required reviewers" gate (human approval before deploy); `dev` deploys
automatically.

Third-party Actions are pinned by commit SHA, re-verified against the
GitHub API at write time rather than copied from another repo's pin —
tags are mutable and can be re-pointed (see the comment above the Trivy
step in the workflow for a concrete example of this happening in practice).

## Live environments

Deployed on the same Hostinger VPS as `django-devsecops-demo`, on
non-colliding subdomains/ports/containers:

- https://bookmarks-dev.vittinanon.io
- https://bookmarks-uat.vittinanon.io
- https://bookmarks-prod.vittinanon.io

## Running it locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt

export DJANGO_SECRET_KEY=dev-only-not-a-real-secret
export DJANGO_DEBUG=true
python manage.py migrate
python manage.py createsuperuser   # or: OWNER_USERNAME=... OWNER_PASSWORD=... python manage.py seed_owner
pytest -v                          # 21 tests, should all pass
python manage.py runserver
```

Or via Docker:

```bash
docker compose up --build
# open http://localhost:8011 (see docker-compose.yml for the port)
```

## Running the security tools locally

```bash
flake8 .                              # lint
black --check .                       # format check
bandit -r . -x ./.venv,./migrations   # SAST
pip-audit -r requirements.txt         # dependency CVEs
```

## Repo layout

```
bookmarks_manager/        Django project (settings, urls, wsgi)
bookmarks/                the one feature app: models, views, forms, templates, tests
specs/001-bookmark-reading-list/   spec.md / plan.md / tasks.md — the SDD trail
.specify/                 Spec Kit scaffold (templates, constitution, helper scripts)
.github/workflows/        the 8-stage DevSecOps pipeline + deploy promotion chain
Dockerfile, docker-compose.yml, docker-entrypoint.sh   container + local deploy config
```

## Related

- [`django-devsecops-demo`](https://github.com/kraisit74/django-devsecops-demo) — the companion repo this pipeline/VPS pattern was ported from (informal CI/CD walkthrough, no SDD framework)
- [GitHub Spec Kit](https://github.com/github/spec-kit) — the SDD toolkit this repo demonstrates
