# Feature Specification: Personal Bookmark & Reading List Manager

**Feature Branch**: `001-bookmark-reading-list`

**Created**: 2026-12-04

**Status**: Draft

**Input**: User description: "Personal Bookmark & Reading List Manager: a lightweight self-hosted clone of Pocket/Raindrop. Single user (the owner) saves URLs with title, auto-fetched description/favicon, assigns tags and a folder/collection, marks items read/unread or archived, searches/filters by tag, collection, read-state, or free text, and can star favorites. No social/sharing features, no browser extension in v1 (manual URL paste or bookmarklet is in scope for input)."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Save a URL and have it auto-enriched (Priority: P1)

The owner pastes a URL into the app. The system fetches the page, extracts
title, description (meta description / og:description), and favicon, and
stores the bookmark immediately even if enrichment partially fails.

**Why this priority**: This is the core value proposition — frictionless
capture is what makes a reading-list tool usable day to day. Without it
there is no product.

**Independent Test**: Paste a known URL (e.g. a news article) and confirm a
new bookmark appears in the list with title/description/favicon populated
within a few seconds, with no other feature required.

**Acceptance Scenarios**:

1. **Given** the owner is on the "Add bookmark" screen, **When** they paste
   a valid URL and submit, **Then** a new bookmark record is created
   immediately with status "unread" and the URL stored verbatim.
2. **Given** a bookmark was just created, **When** metadata fetch succeeds,
   **Then** the bookmark's title, description, and favicon are updated
   without the owner having to refresh manually (poll or re-render on
   next list view is acceptable).
3. **Given** metadata fetch fails (page unreachable, non-HTML content,
   timeout), **When** this happens, **Then** the bookmark still exists
   using the raw URL as a fallback title, with no error shown to the owner
   that blocks saving.
4. **Given** the owner submits a malformed string that is not a valid URL,
   **When** they submit, **Then** the system rejects it with a clear
   inline validation message and does not create a bookmark.

---

### User Story 2 - Organize with tags and collections (Priority: P2)

The owner assigns one or more tags and an optional single collection
(folder) to a bookmark, at save time or later, to organize a growing list.

**Why this priority**: Organization is what turns a pile of saved links
into a usable reading list, but it is secondary to the save/capture flow
working at all.

**Independent Test**: Create two bookmarks, tag one "work" and put it in a
"Reading" collection, tag the other "personal" with no collection, then
filter the list by tag and by collection and confirm each filter returns
only the matching bookmark.

**Acceptance Scenarios**:

1. **Given** an existing bookmark, **When** the owner adds tags (free-text,
   comma-separated or similar), **Then** the tags are saved and reusable
   (selectable) on future bookmarks.
2. **Given** an existing bookmark, **When** the owner assigns it to a
   collection (creating a new one by name if it doesn't exist), **Then**
   the bookmark appears under that collection in the collection view.
3. **Given** bookmarks tagged/filed differently, **When** the owner filters
   the list by a tag or a collection, **Then** only matching bookmarks are
   shown.

---

### User Story 3 - Track reading state and favorites (Priority: P2)

The owner marks a bookmark as read/unread or archived, and can star/unstar
it as a favorite, to track progress through their reading backlog.

**Why this priority**: Read-state tracking is what makes this a "reading
list" rather than a flat bookmark dump — necessary for the product's
stated purpose but buildable right after capture + organization.

**Independent Test**: Mark a bookmark read, confirm it leaves the default
"unread" view and appears in an "all"/"read" view; star it and confirm it
appears in a "favorites" view.

**Acceptance Scenarios**:

1. **Given** an unread bookmark, **When** the owner marks it read, **Then**
   its status changes to "read" and it no longer appears in the default
   unread-first view (but remains visible in an "all" or "read" filter).
2. **Given** any bookmark, **When** the owner archives it, **Then** it is
   hidden from the main list but remains retrievable via an "archived"
   filter (never hard-deleted by this action).
3. **Given** any bookmark, **When** the owner stars it, **Then** it appears
   in a "favorites" view; unstarring removes it from that view without
   affecting read/archived state.

---

### User Story 4 - Search and filter the full list (Priority: P3)

The owner searches saved bookmarks by free text (matching title,
description, or URL) and combines that with tag/collection/read-state
filters to quickly relocate something saved previously.

**Why this priority**: Valuable once the list grows past a handful of
items, but the list is still usable via scrolling/tag-filters alone
without full-text search for an MVP demo.

**Independent Test**: Save 5+ bookmarks with varied titles, search a
keyword present in only one title/description, and confirm only that
bookmark is returned; combine the search with a tag filter and confirm the
result narrows further.

**Acceptance Scenarios**:

1. **Given** multiple bookmarks exist, **When** the owner enters a search
   term, **Then** results include bookmarks whose title, description, or
   URL contains that term (case-insensitive).
2. **Given** an active search term, **When** the owner also applies a tag,
   collection, or read-state filter, **Then** results satisfy both the
   search term and the filter(s) simultaneously.
3. **Given** no bookmarks match the current search/filter combination,
   **When** this happens, **Then** the list shows an explicit empty-state
   message rather than looking broken or blank with no explanation.

---

### Edge Cases

- What happens when the owner pastes a URL that is already saved? → System
  MUST detect the duplicate (by normalized URL) and surface the existing
  bookmark rather than silently creating a second copy.
- What happens when a saved page's metadata changes later (new title)? →
  Out of scope for v1; no automatic re-fetch/refresh of existing bookmarks.
- How does the system handle extremely long titles/descriptions fetched
  from a page? → Truncate for display with the full value preserved in
  storage.
- What happens when the fetched favicon URL itself 404s? → Fall back to a
  generic default icon; never blocks saving the bookmark.
- What happens when the owner deletes a bookmark? → Hard delete is
  permitted (distinct from archive) with a confirmation step, since there
  is no multi-user undo/trash requirement in v1.
- What happens when a collection has zero bookmarks left after one is
  moved out? → The empty collection remains (not auto-deleted); owner can
  delete it explicitly.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow the owner to create a bookmark by
  submitting a URL.
- **FR-002**: System MUST validate the submitted value is a well-formed
  `http(s)://` URL before creating the bookmark, rejecting other input with
  an inline error.
- **FR-003**: System MUST attempt to fetch and store the target page's
  title, meta description, and favicon asynchronously relative to the save
  action (the save itself must not block/fail on fetch failure).
- **FR-004**: System MUST fall back to the raw URL as the display title
  when title fetch fails or the page has none.
- **FR-005**: System MUST detect duplicate bookmarks by normalized URL
  (scheme+host+path, ignoring trailing slash/fragment) and prevent a second
  record, surfacing the existing one instead.
- **FR-006**: System MUST allow assigning zero or more free-text tags to a
  bookmark, reusable across bookmarks.
- **FR-007**: System MUST allow assigning zero or one collection (folder)
  to a bookmark, creating a new collection by name on first use.
- **FR-008**: System MUST support three read states per bookmark: unread
  (default), read, and archived — archived is independent of read/unread
  and does not delete the record.
- **FR-009**: System MUST allow starring/unstarring any bookmark
  independent of its read state.
- **FR-010**: System MUST provide a default list view that shows unread,
  non-archived bookmarks, newest-first.
- **FR-011**: System MUST provide filter views for: all, read, archived,
  favorites, a specific tag, and a specific collection.
- **FR-012**: System MUST provide free-text search across title,
  description, and URL, case-insensitive, combinable with the filters in
  FR-011.
- **FR-013**: System MUST allow permanently deleting a bookmark, with an
  explicit confirmation step.
- **FR-014**: System MUST restrict all bookmark data to the single
  authenticated owner account — no public/anonymous access to bookmark
  content (login required for every bookmark CRUD and view operation).
- **FR-015**: System MUST persist all data (bookmarks, tags, collections)
  across restarts (database-backed, not in-memory only).

### Key Entities

- **Bookmark**: a saved URL. Attributes: URL (normalized + raw), title,
  description, favicon URL, read state (unread/read), archived flag,
  favorite flag, created timestamp. Relationships: many-to-many with Tag,
  many-to-one with Collection (optional).
- **Tag**: a free-text label, unique by name, reusable across many
  Bookmarks.
- **Collection**: a named folder, unique by name, groups many Bookmarks
  (a Bookmark belongs to at most one Collection).
- **Owner (User)**: the single authenticated account that owns all
  Bookmarks/Tags/Collections in this instance.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A new bookmark is saved and visible in the list within 2
  seconds of submission, with metadata enrichment appearing within 10
  seconds when the target page is reachable.
- **SC-002**: The owner can go from "paste URL" to "bookmark tagged and
  filed in a collection" in 3 interactions or fewer.
- **SC-003**: Filtering or searching a list of 100+ bookmarks returns
  results in under 1 second.
- **SC-004**: 100% of bookmark CRUD and view operations require
  authentication — zero unauthenticated access paths to bookmark data.
- **SC-005**: The demo deploys and serves HTTP 200 on its own dedicated
  dev/uat/prod subdomains, distinct from and non-disruptive to the
  existing `django-devsecops-demo` dev/uat/prod environments running on
  the same VPS.

## Assumptions

- Single-user scope: one owner account per deployment, seeded/created at
  deploy time — no public self-registration in v1.
- "Auto-fetched description/favicon" means server-side fetch of the
  target page's HTML `<head>` (title, meta description, favicon link /
  default `/favicon.ico`) — no headless-browser rendering of JS-heavy
  pages in v1.
- Manual URL paste is the only input method for v1; a bookmarklet/browser
  extension is explicitly out of scope unless Krist asks to extend scope
  later (per the original description, "in scope for input" language is
  treated as a stretch goal, not a v1 requirement, to protect the
  2026-12-06 deadline).
- No sharing/social features, no multi-user, no comments — matches the
  "no social/sharing features" instruction directly.
- Tech stack, exact data store, and deployment specifics are decided in
  `plan.md`, not here (per Spec-Driven Development — this document is
  implementation-agnostic).
