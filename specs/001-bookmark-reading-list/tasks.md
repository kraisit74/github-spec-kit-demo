---
description: "Task list for Personal Bookmark & Reading List Manager (001-bookmark-reading-list)"
---

# Tasks: Personal Bookmark & Reading List Manager

**Input**: `specs/001-bookmark-reading-list/{spec.md,plan.md}`

**Tests**: Included — Constitution Principle II (Test-First) requires at least
one automated test per user story before it's considered done.

**Organization**: Grouped by user story (US1-US4 map to spec.md priorities
P1/P2/P2/P3), each independently testable/demoable.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [ ] T001 Create Django project `bookmarks_manager` + app `bookmarks`, `requirements.txt` (Django, requests, beautifulsoup4, gunicorn, whitenoise, pytest, pytest-django)
- [ ] T002 [P] Configure `settings.py`: `SECURE_PROXY_SSL_HEADER`, `CSRF_TRUSTED_ORIGINS` set unconditionally (lesson from `django-devsecops-demo`, not gated on `DEBUG`), env-driven `SECRET_KEY`/`ALLOWED_HOSTS`/`DEBUG`
- [ ] T003 [P] Configure `pytest.ini`/`pyproject.toml` for pytest-django + flake8/black config (reused from first demo)

## Phase 2: Foundational (blocks all user stories)

- [ ] T004 Create `Tag` model (`name` unique) in `bookmarks/models.py`
- [ ] T005 Create `Collection` model (`name` unique) in `bookmarks/models.py` (depends on T004 file)
- [ ] T006 Create `Bookmark` model: url, url_normalized (unique, indexed), title, description, favicon_url, is_read, is_archived, is_favorite, created_at, tags (M2M Tag), collection (FK Collection, null=True) — depends on T004/T005
- [ ] T007 Write `normalize_url()` helper (scheme+host+path, strip trailing slash/fragment) + model `save()` override enforcing dedup per FR-005, in `bookmarks/models.py`
- [ ] T008 Generate + apply initial migration
- [ ] T009 Django auth: single owner account via `createsuperuser`-style management command or seed migration (FR-014 — login required for all views); wire `LOGIN_REQUIRED` via middleware or `@login_required` on every view
- [ ] T010 `bookmarks/services/metadata.py`: `fetch_metadata(url, timeout=3)` using `requests`+`BeautifulSoup` → returns (title, description, favicon_url), catching all exceptions and returning `(None, None, None)` on any failure/timeout (plan.md Constraints)

**Checkpoint**: Models + auth + metadata service ready — user stories can start.

## Phase 3: User Story 1 — Save a URL and have it auto-enriched (P1) 🎯 MVP

### Tests (write first, confirm failing)
- [ ] T011 [P] [US1] `bookmarks/tests/test_models.py`: normalization + dedup (FR-005) — covers "paste a URL already saved" edge case
- [ ] T012 [P] [US1] `bookmarks/tests/test_metadata.py`: fetch success, timeout, non-HTML content → all three fallback paths (edge cases)
- [ ] T013 [P] [US1] `bookmarks/tests/test_views.py::test_add_bookmark_*`: valid URL creates unread bookmark (AS1), malformed URL rejected inline (AS4), fetch-failure still saves with URL as title (AS3)

### Implementation
- [ ] T014 [US1] `bookmarks/forms.py`: `AddBookmarkForm` (URLField, FR-002 validation)
- [ ] T015 [US1] `bookmarks/views.py`: `add_bookmark` view — create row, call `fetch_metadata`, update row synchronously before response (depends on T006, T010, T014)
- [ ] T016 [US1] `bookmarks/views.py` + `templates/bookmarks/list.html`: default list view (unread, non-archived, newest-first — FR-010)
- [ ] T017 [US1] `templates/bookmarks/add.html` + `bookmarks/urls.py` wiring

**Checkpoint**: Paste-URL → enriched bookmark in list works end-to-end; demoable alone.

## Phase 4: User Story 2 — Organize with tags and collections (P2)

### Tests
- [ ] T018 [P] [US2] `test_views.py::test_tagging_and_collections`: add tags, assign/create collection, filter by each (AS1-3)

### Implementation
- [ ] T019 [US2] `bookmarks/forms.py`: extend form with comma-separated tags field + collection select/create-by-name (FR-006, FR-007)
- [ ] T020 [US2] `bookmarks/views.py`: tag/collection assignment on create+edit; `tag_detail`/`collection_detail` filtered list views
- [ ] T021 [US2] Templates: tag chips + collection sidebar in `list.html`

**Checkpoint**: US1 + US2 both independently demoable.

## Phase 5: User Story 3 — Track reading state and favorites (P2)

### Tests
- [ ] T022 [P] [US3] `test_views.py::test_state_transitions`: mark read (AS1), archive (AS2, never hard-deletes), star/unstar (AS3)

### Implementation
- [ ] T023 [US3] `bookmarks/views.py`: `toggle_read`, `toggle_archive`, `toggle_favorite` endpoints (FR-008, FR-009)
- [ ] T024 [US3] Filter views: all / read / archived / favorites (FR-011)
- [ ] T025 [US3] `bookmarks/views.py::delete_bookmark` with confirmation template (FR-013, edge case: hard delete distinct from archive)

**Checkpoint**: US1-US3 independently demoable.

## Phase 6: User Story 4 — Search and filter the full list (P3)

### Tests
- [ ] T026 [P] [US4] `test_views.py::test_search`: text match across title/description/url (AS1), combined with tag/collection/state filter (AS2), empty-state message (AS3)

### Implementation
- [ ] T027 [US4] `bookmarks/views.py`: search query param (`icontains` across title/description/url) composable with existing filter query params (FR-012)
- [ ] T028 [US4] `templates/bookmarks/list.html`: search box + empty-state partial

**Checkpoint**: All 4 user stories independently functional — full spec satisfied.

## Phase 7: Polish & DevSecOps Pipeline

- [ ] T029 `Dockerfile` (non-root `app` user — apply the UID/bind-mount lesson from `django-devsecops-demo` proactively, don't wait for the same bug to recur)
- [ ] T030 `docker-compose.yml`, parameterized by `.env` (port, `DJANGO_ALLOWED_HOSTS`, `DJANGO_SECRET_KEY`) — no ports/hostnames hardcoded in the image
- [ ] T031 Port `.github/workflows/devsecops-pipeline.yml` from `django-devsecops-demo`: same 8 stages + push-image + deploy-dev/uat/prod jobs, re-pointed at this repo's image name and this project's `SSH_HOST`/`SSH_USER`/`SSH_PRIVATE_KEY`/`DJANGO_SECRET_KEY` Environment secrets — verify every pinned Action SHA against the GitHub API before committing (constitution Development Workflow)
- [ ] T032 GitHub Environments `dev`/`uat`/`production` with required reviewers on uat/production (same pattern, this repo)
- [ ] T033 VPS: create `~/github-spec-kit-demo/{dev,uat,prod}/` dirs, add 3 Caddy site blocks (`bookmarks-dev/uat/prod.vittinanon.io` → loopback `8011/8012/8013`), DNS A records, reload Caddy
- [ ] T034 End-to-end verify: all 3 URLs return HTTP 200, confirm `django-devsecops-demo`'s own dev/uat/prod are unaffected (constitution: must never collide)
- [ ] T035 [P] Update `01-Projects/Spec-Driven Development Demo.md` Outcome section + close out once deployed

## Dependencies & Execution Order

- Setup (Phase 1) → Foundational (Phase 2) blocks all user stories
- US1 (P1) must land first — it's the MVP; US2/US3/US4 build on its models/views but are each independently testable per their own Acceptance Scenarios
- Phase 7 (pipeline + deploy) depends on at least US1 being complete and tested; doesn't need to wait for US4 if time runs short before 2026-12-06 — **US1-US3 deployed and green is an acceptable fallback scope if the deadline forces a cut, US4 (search) is the first thing to drop**

## Notes

- Commit after each user-story checkpoint, not after every task.
- If the 2026-12-06 deadline is at risk, cut scope at the Phase boundary (drop Phase 6/US4 search first, per Constitution Principle IV) — never skip the Phase 7 pipeline/security stages to save time (Principle III, non-negotiable).
