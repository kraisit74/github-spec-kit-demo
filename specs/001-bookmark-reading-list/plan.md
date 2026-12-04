# Implementation Plan: Personal Bookmark & Reading List Manager

**Branch**: `001-bookmark-reading-list` | **Date**: 2026-12-04 | **Spec**: `specs/001-bookmark-reading-list/spec.md`

**Input**: Feature specification from `specs/001-bookmark-reading-list/spec.md`

## Summary

A single-user, Django-based bookmark/reading-list manager. The owner pastes
a URL; the server validates it, saves it immediately, then synchronously
fetches the target page (short timeout) to enrich title/description/
favicon, falling back gracefully on any fetch failure. Bookmarks carry
tags (M2M), an optional collection (FK), read/archived/favorite flags, and
support combined search+filter. Reuses the DevSecOps 8-stage pipeline,
VPS, and deploy pattern proven on `django-devsecops-demo`, on new
non-colliding infra.

## Technical Context

**Language/Version**: Python 3.12, Django 5.x

**Primary Dependencies**: Django, `requests` (page fetch), `beautifulsoup4`
(HTML `<head>` parsing for title/description/favicon), `gunicorn` (prod
WSGI server), `whitenoise` (static files without a separate web server
hop) — deliberately no Celery/Redis/task queue (see Complexity Tracking).

**Storage**: SQLite (`db.sqlite3`, bind-mounted per environment — same
pattern and known UID/permissions fix as `django-devsecops-demo`).

**Testing**: `pytest` + `pytest-django`, covering model validation (URL
normalization/dedup), view behavior per user story, and the metadata-fetch
fallback path (mocked HTTP).

**Target Platform**: Linux server (Docker container), deployed behind
Caddy (TLS termination) on the existing Hostinger VPS.

**Project Type**: Web application (server-rendered, single Django
project — no separate frontend/backend split; this is a demo, not a SPA).

**Performance Goals**: Meets spec SC-001/SC-003 — list/search/filter
queries under 1s at 100+ bookmarks (achievable with indexed FKs/M2M and
SQLite at this scale, no caching layer needed).

**Constraints**: Single container per environment, loopback-only port
binding (Caddy is the only public ingress), metadata fetch MUST timeout
within 3s so a slow/unreachable target page never blocks the save request
past SC-001's 2-second budget by more than the fetch's own timeout.

**Scale/Scope**: Single owner account, demo-scale data (tens to low
hundreds of bookmarks) — no sharding/pagination-at-scale concerns.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|---|---|---|
| I. Spec-First | spec.md approved by Krist before this plan was written | ✅ Pass |
| II. Test-First | `pytest-django` suite planned per user story before `/speckit.implement` writes views | ✅ Pass (enforced in tasks.md ordering) |
| III. Security by Default | Same 8-stage pipeline (Lint→Test→SAST→Dep-scan→Secret-scan→Build→Container-scan→SBOM) ported from `django-devsecops-demo`, adjusted only for this repo's deps | ✅ Pass |
| IV. Simplicity (YAGNI) | No Celery/Redis/queue; synchronous fetch-with-timeout instead of a background job system | ✅ Pass — see Complexity Tracking for the one deviation considered and rejected |
| V. Build Once, Promote Same Artifact | Single image tag (`github.sha`) pushed to `ghcr.io/kraisit74/github-spec-kit-demo`, deployed unchanged to dev/uat/prod | ✅ Pass |

No violations requiring justification beyond the note in Complexity
Tracking below.

## Project Structure

### Documentation (this feature)

```text
specs/001-bookmark-reading-list/
├── plan.md              # This file
├── data-model.md         # Phase 1 output
├── quickstart.md         # Phase 1 output
└── tasks.md              # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
bookmarks_manager/          # Django project package (settings, urls, wsgi)
├── settings.py
├── urls.py
└── wsgi.py

bookmarks/                  # Django app — the one feature app for this demo
├── models.py              # Bookmark, Tag, Collection
├── views.py                # list/add/detail/toggle-read/archive/star/delete
├── forms.py                # AddBookmarkForm (URL input + validation)
├── services/
│   └── metadata.py          # fetch_metadata(url) -> title/description/favicon, timeout-guarded
├── urls.py
├── templates/bookmarks/     # server-rendered templates
├── migrations/
└── tests/
    ├── test_models.py        # URL normalization, dedup
    ├── test_views.py         # one test per acceptance scenario, grouped by user story
    └── test_metadata.py      # fetch success / timeout / non-HTML fallback (mocked)

manage.py
requirements.txt
Dockerfile
docker-compose.yml           # environment-parameterized via .env (port/subdomain injected at deploy, not baked into the image)
.github/workflows/devsecops-pipeline.yml
```

**Structure Decision**: Single Django project + single app (`bookmarks`) —
Option 1 (single project) from the template options. A multi-app split
isn't justified at this scope (one feature, one spec); splitting further
would violate Principle IV (Simplicity).

## Deployment Infra (reuses `django-devsecops-demo`'s proven pattern, new non-colliding identifiers)

| | django-devsecops-demo (existing, untouched) | github-spec-kit-demo (this project) |
|---|---|---|
| Subdomains | dev/uat/prod.vittinanon.io | **bookmarks-dev/uat/prod.vittinanon.io** |
| Loopback ports | 8001/8002/8003 → container :8000 | **8011/8012/8013** → container :8000 |
| VPS directory | `~/django-devsecops-demo/{dev,uat,prod}/` | **`~/github-spec-kit-demo/{dev,uat,prod}/`** |
| Docker Compose project name | `django-devsecops-demo` (default, from dir name) | **`bookmarks`** (explicit `-p bookmarks` / `COMPOSE_PROJECT_NAME`, so container/network/volume names never collide even if directory names ever overlapped) |
| ghcr.io image | `ghcr.io/kraisit74/django-devsecops-demo` | `ghcr.io/kraisit74/github-spec-kit-demo` |
| GitHub Environments | `dev`/`uat`/`production` on that repo | `dev`/`uat`/`production` on **this** repo (separate secret sets, same VPS target) |

Caddy: append 3 new site blocks to the existing Caddyfile (same file,
auto-HTTPS via Let's Encrypt) rather than a second Caddy instance.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|---------------------------------------|
| *(none — table kept for record)* | Considered adding Celery+Redis for metadata fetch to be truly async | Rejected: adds two new services (broker + worker) to a single-container demo for a fetch that completes in low seconds; a 3s-timeout synchronous fetch meets SC-001 without the extra infra, consistent with Principle IV |
