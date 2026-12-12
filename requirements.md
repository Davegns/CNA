# CNA Homepage Clone — Requirements

## 1. Objective

Create a desktop-format clone of the CNA homepage (https://www.channelnewsasia.com/) for educational, non-commercial use.

The clone must be content-managed: authorised employees add, edit, delete, preview, and publish homepage content through a WordPress-style admin panel. The public site is rendered from those records, never from hardcoded markup.

## 2. Scope

### In scope

- Desktop homepage at a 1440 px design target.
- Header, hero grid, short rail, More Top Stories, Podcasts rail, section modules, Discover-more strip, Trending river, footer.
- WordPress-style admin panel for all homepage content.
- Keyword search from the header with a results page.
- Minimal story page so story links resolve (full article experience is out of scope).
- Seeded fake content for testing.

### Out of scope

Everything else described in `Features.md`, including: user accounts and personalisation, newsletters and subscriptions, comments, saved articles, live-updating breaking news, video playback, audio playback, interactives, visual stories, branded/advertorial formats, mobile apps, and non-homepage listing pages.

## 3. Homepage feature requirements

### 3.1 Header

- CNA-style brand mark, primary navigation, and secondary section row.
- Primary destinations: News, CNA Insider, Lifestyle, Luxury, Watch, Listen.
- Header search field that submits to the search results page.
- Account/sign-in control (visual only; authentication is out of scope).
- Navigation labels, search control, and sign-in control must be fully visible at 1440 px and must not clip or wrap into the logo.
- Header stays reachable while scrolling (sticky) without covering in-page anchors.

### 3.2 Hero grid

- One lead story with a large 16:9 image, section label, headline, and summary.
- Four supporting stories with smaller images and headlines.
- Clear hierarchy between lead and supporting stories.
- Exactly five stories render; fewer available stories degrade gracefully without empty gaps.

### 3.3 Short rail

- Compact vertical list of 6–8 brief items.
- Each item shows a small thumbnail (4:3), headline, section label, and relative time.
- Rail sits beside the hero grid at desktop width.

### 3.4 More Top Stories

- Ranked list of 6–10 curated stories.
- Rank number, headline, section label, and image thumbnail.
- Order is editor-controlled through the admin panel.

### 3.5 Podcasts rail

- Horizontal rail of podcast cards.
- Each card shows square cover art, programme name, episode title, and duration label.
- Display only: no audio playback, no player controls.
- Cards link to an external programme URL when one is supplied.

### 3.6 Section modules

- Reusable modules for Singapore, Asia, World, Business, Sport, and Lifestyle.
- Each module has a section heading, "More" link, one lead story, and four secondary stories.
- Modules share one card component and one grid rhythm.

### 3.7 Discover-more strip

- Strip of clickable topic and section buttons.
- Editors choose the topics and their order.
- All buttons must fit inside the desktop container; extra items wrap rather than overflow.

### 3.8 Trending river

- Numbered, ranked stream of 10 trending stories.
- Shows rank, headline, section, and publication time.
- Continuous vertical flow with dividers, no horizontal scrolling.

### 3.9 Footer

- Brand block, link columns (About, Contact, Advertise, Terms, Privacy, Platforms), and legal row.
- Link columns and labels fully visible at 1440 px.
- Visually separated from editorial content.

## 4. Content management requirements

### 4.1 Editing experience

- WordPress-style dashboard at `/admin/`, showing recent activity, quick links, and the content tree.
- Content types appear as list screens with search, filters, bulk actions, and pagination.
- Add, edit, delete, duplicate, and reorder actions for every homepage module.
- WYSIWYG rich-text editing for body copy.
- Media library with upload, search, alt text, focal point, and reuse across stories.
- Module editor where editors add, remove, and drag-reorder homepage modules.
- Clear field help text and validation errors written for non-technical editors.

### 4.2 Publishing workflow

- Draft, In review, and Published states.
- Preview of unpublished changes on the real homepage template.
- Revision history with compare and revert.
- Scheduled publishing (set a future go-live time).
- Publish permission restricted to authorised roles.

### 4.3 Roles and access

- Groups: Administrator, Editor, Contributor.
  - Contributor: create and edit own drafts.
  - Editor: publish, schedule, and edit all content.
  - Administrator: users, groups, site settings, navigation, and modules.
- Admin login required for every management screen; no public write endpoints.
- Session timeout, secure cookies, CSRF protection, and login rate limiting.

### 4.4 Content rules

- A story cannot be published without a title, slug, section, hero image with alt text, and publication date.
- Homepage modules validate their own minimum story counts before publishing.
- Editorial ordering is stored explicitly, not inferred from publication date.
- Deleting a story removes it from modules without breaking page render.
- All content is stored in editable records, never in page markup.

## 5. Recommended implementation approach

### 5.1 Stack decision

Build the site as a **Wagtail CMS project on Django**, server-rendered with Django templates and HTMX. This keeps the application Python-first: content modelling, admin UI, routing, validation, search, and rendering all live in Python. No SPA framework and no Node runtime are required.

| Layer | Choice | Why |
| --- | --- | --- |
| CMS and admin | Wagtail 8.1 | Python-native WordPress equivalent: page tree, rich text, media library, drafts, revisions, preview, scheduling, workflow, granular permissions |
| Web framework | Django 6.1 (or 5.2 LTS) | Mature, batteries included, supported by Wagtail |
| Language | Python 3.13 baseline, 3.14 optional | Inside the supported range for Django 6.1 and Wagtail 8.1 |
| Templates | Django templates + HTMX 2 | Server-rendered HTML, partial updates without a JS build |
| Styling | Tailwind CSS v4 via standalone CLI | Design tokens in one config file, no Node dependency, small output |
| Database | PostgreSQL 17+ | Required for reliable full-text search, JSON fields, and concurrency |
| DB driver | psycopg 3 | Current supported PostgreSQL adapter for Django |
| Cache and sessions | Redis 7+ | Fragment caching, session store, rate limiting |
| Static files | WhiteNoise | Compression and cache headers without a separate web server |
| Media storage | Local in development, S3-compatible in production | Portable and swappable |
| App server | Granian | Current Rust-based ASGI/WSGI server, one dependency for HTTP/1 and HTTP/2 |
| Dependency manager | uv | Fast, lockfile-based, current Python packaging standard |
| Lint and format | Ruff | Single tool for linting and formatting |
| Tests | pytest-django + Playwright (Python) | Unit, integration, and desktop visual checks in one language |
| Deployment | Docker Compose or container platform | Reproducible builds and simple hosting |

### 5.2 Verdict on alternatives

- **Django admin alone** is a data-entry tool, not a newsroom CMS. It lacks page preview, revisions, editorial workflow, and a media library that non-technical editors expect.
- **django CMS** is viable but its editor and media handling are less polished than Wagtail's for editorial sites.
- **FastAPI + SQLAdmin** would require building the CMS surface from scratch; it is a poor fit for content editing.
- **Flask + Flask-Admin** has the same gap with a smaller ecosystem.
- **Headless CMS + separate frontend** adds a second runtime and a JS build pipeline, against the Python-first constraint.

### 5.3 Version baseline (verified December 2026)

- Wagtail **8.1** (released 2 November 2026) supports Django 5.2, 6.0, and 6.1, and Python 3.11–3.15.
- Django **6.1.4** is the current release; Django **5.2 LTS** remains security-supported until 30 April 2028 and is the conservative pick if long-term support matters more than new features.
- Pin exact versions in `pyproject.toml` and commit `uv.lock`.

### 5.4 WordPress concept mapping

| WordPress | This project |
| --- | --- |
| Posts | `StoryPage` |
| Pages | `Homepage` page and section landing pages (future) |
| Blocks / page builder | StreamField module blocks on the homepage |
| Media library | Wagtail image library with renditions |
| Revisions | Wagtail revisions |
| Preview | Wagtail page preview |
| Schedule | Wagtail scheduled publishing |
| Categories / tags | `Section` and `Topic` |
| Menus | `NavigationSettings` snippets |
| Users and roles | Django auth + Wagtail groups and permissions |
| Plugins | Django apps |
| Themes | Django templates and Tailwind tokens |

## 6. Site architecture

### 6.1 Project layout

```
cna_clone/
  manage.py
  config/
    settings/base.py, dev.py, prod.py
    urls.py
    asgi.py, wsgi.py
  home/
    models.py, blocks.py, views.py
    templates/home/homepage.html
    templates/home/partials/
  news/
    models.py, blocks.py
    templates/news/story_page.html
    templates/news/partials/
  podcasts/
    models.py, snippets.py
  navigation/
    models.py, templates/navigation/
  search/
    views.py, templates/search/
  seed/
    management/commands/seed_demo_content.py
    factories.py
  templates/base.html, partials/
  static/css/, static/js/
  seed_assets/
  tests/
```

### 6.2 Core data model

- `Section`: name, slug, display order.
- `Topic`: name, slug.
- `Author`: name, role, photo.
- `StoryPage`: title, slug, dek, section, topics, authors, hero image, hero caption, body blocks, published date, updated date, sponsored flag, canonical URL, search description.
- `PodcastShow`: name, slug, cover, description, external URL.
- `PodcastEpisode`: show, title, cover, duration label, published date, external URL.
- `Homepage`: module blocks, SEO fields, social image.
- `NavigationSettings`: primary items, secondary items, footer columns, legal links.

Body content uses typed blocks only: paragraph, heading, image, quote, list, embed. No raw HTML field.

### 6.3 Homepage module blocks

The homepage is an ordered StreamField of module blocks, so editors can add, remove, and reorder modules:

- `HeroGridBlock`: lead story + up to four supporting stories.
- `ShortRailBlock`: heading + up to eight story references.
- `TopStoriesBlock`: heading + ranked story references.
- `PodcastRailBlock`: heading + podcast episode references.
- `SectionModuleBlock`: section + lead story + secondary stories + "More" link.
- `DiscoverMoreBlock`: heading + ordered topic/section buttons.
- `TrendingRiverBlock`: heading + ten ranked story references.

Reference blocks use page choosers with limits, so an editor cannot overfill a module and break the layout.

### 6.4 Template components

One card partial with variants (`lead`, `standard`, `compact`, `horizontal`, `ranked`) is reused by hero, short rail, top stories, section modules, and trending river.

## 7. Admin panel behaviour

- `/admin/` dashboard with a site summary and recent edits.
- "Homepage" page opens a block editor with collapsible modules and drag handles.
- Story chooser opens a searchable modal with thumbnail previews.
- Image chooser shows renditions and enforces alt text.
- Publish bar shows Save draft, Preview, Submit for review, Publish, and Schedule.
- Status badges show Draft, In review, Scheduled, Live, and Expired.
- Validation blocks publishing when required fields or module limits fail, with plain-language messages.
- Audit trail records who changed what and when.

## 8. Frontend implementation

### 8.1 Rendering approach

- Django templates render complete HTML on the server.
- HTMX handles search suggestions and any partial refresh; no client-side routing.
- Tailwind tokens define type scale, spacing, colour, and breakpoints in one file.
- JavaScript is optional enhancement only; the page must work with JS disabled.

### 8.2 Desktop layout specification

- Design target: 1440 px wide viewport.
- Content container: 1280 px maximum, centred.
- Grid: 12 columns, 24 px gutters.
- Module vertical rhythm: 48 px, with 1 px rules between modules.
- Image ratios: 16:9 hero, 4:3 cards, 1:1 podcast covers, 3:2 footer-adjacent thumbnails.
- Type scale: 40/28/20/17/14 px, with line heights 1.1 to 1.5.
- Breakpoints: 1440 default, 1280 wide, 1024 tablet, 768 and 375 fallbacks that stack modules.
- No element may exceed its container: use `min-width: 0`, `max-width: 100%`, and `overflow-wrap` on headlines.
- No horizontal page scroll at any supported width.
- Above-the-fold hero image is eager and high priority; everything below is lazy.

### 8.3 Acceptance of layout

- All eight modules and both chrome regions render from admin data.
- Removing or reordering a module in admin changes the page without code edits.
- Every headline, label, and button is fully visible at 1440 px.

## 9. Search

- Header form submits `GET /search/?q=`.
- Results come from Wagtail's search backend over story title, dek, and body.
- Results page shows the query, result count, and story cards.
- Empty query, no results, and server error states are explicit.
- Query string is escaped in output.

## 10. Seeded test content

- Management command `seed_demo_content`, idempotent, with `--purge` to reset.
- Creates sections, topics, authors, 40 stories, 6 podcast shows with 18 episodes, navigation, footer links, and a complete homepage.
- All seeded headlines start with `[DEMO]` so test content is never mistaken for real content.
- Seed images come from `seed_assets/`; the site never hotlinks the live CNA site at runtime.
- Demo images are abstract artwork with no wording baked into the pixels, so a cropped
  landscape card, square podcast cover, or thumbnail never displays cut-off text.
- Seeding is safe to rerun and does not duplicate records.

## 11. Performance, SEO and accessibility

- Targets on desktop: LCP under 2.5 s, CLS under 0.1, initial JS under 50 KB gzipped.
- Responsive image renditions with `srcset`, explicit width and height, and lazy loading below the fold.
- Fragment caching for module output, with cache invalidation on publish.
- Querysets use `select_related` and `prefetch_related`; the homepage runs a fixed, small number of queries.
- Per-page meta title, description, canonical URL, Open Graph, and JSON-LD `NewsArticle` for stories.
- Sitemap and robots rules exclude admin, preview, and search routes.
- WCAG 2.2 AA: semantic landmarks, correct heading order, visible focus, skip link, keyboard-operable controls, text alternatives, and no colour-only meaning.

## 12. Security

- Secrets from environment variables; none committed.
- HTTPS-only, HSTS, secure and HttpOnly cookies, CSRF protection.
- Login rate limiting and optional two-factor authentication for staff.
- Least-privilege groups; no shared accounts.
- Upload validation for type and size; images re-encoded on upload.
- Dependencies pinned and scanned in CI.
- Daily database and media backups with a tested restore procedure.

## 13. Local development, testing and deployment

### Development

```
uv sync
uv run manage.py migrate
uv run manage.py seed_demo_content
uv run manage.py runserver
```

PostgreSQL and Redis run through `docker compose up -d db redis`.

### Testing

- `pytest` covers model validation, module limits, permissions, seed idempotency, and search.
- Playwright checks the homepage at 1440×900 and 1280×800, asserting `scrollWidth <= clientWidth`.
- Playwright captures screenshots for comparison against `screenshots/` references.
- `ruff check` and `ruff format --check` run in CI.
- An accessibility scan with axe-core runs against the homepage.

### Deployment

- Container image builds with uv and serves through Granian.
- `collectstatic` output served by WhiteNoise; media in S3-compatible storage.
- Managed PostgreSQL and Redis, with `migrate` and `seed` as release steps.
- Health endpoint at `/healthz/`; structured logs and error reporting enabled.

## 14. Acceptance criteria

1. `/admin/` allows a Contributor to draft a story and an Editor to preview, schedule, and publish it.
2. Publishing a story makes it available to every module that references it.
3. The homepage renders header, hero grid, short rail, More Top Stories, Podcasts rail, section modules, Discover-more strip, Trending river, and footer from CMS data.
4. Reordering or removing a module in admin changes the rendered homepage without a deploy.
5. Search returns matching stories and handles empty, no-result, and error states.
6. `seed_demo_content` produces a complete, browsable site with `[DEMO]` content.
7. No layout clipping or horizontal scroll at 1440, 1280, 1024, 768, and 375 px.
8. Lighthouse desktop scores of 90+ for performance, accessibility, best practices, and SEO.

## 15. References

- Wagtail 8.1 release notes — https://docs.wagtail.org/en/stable/releases/8.1.html
- Wagtail supported Django and Python versions — https://docs.wagtail.org/en/stable/releases/upgrading.html
- Django release and support timeline — https://endoflife.date/django
- HTMX documentation — https://htmx.org/docs/
- Tailwind CSS documentation — https://tailwindcss.com/docs
- Granian server — https://github.com/emmett-framework/granian

## 16. Implementation status

The local build implements every `Now` item from the approved acceptance list.

### Run it

```
python3 -m venv .venv
.venv/bin/pip install wagtail beautifulsoup4 pytest pytest-django playwright
.venv/bin/playwright install chromium
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo_content
.venv/bin/python manage.py runserver
```

- Site: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/ (`admin` / `admin12345`)

### Test it

```
.venv/bin/python -m pytest
```

134 tests cover the header, every homepage module, footer, admin editing,
publishing workflow, roles, content rules, data model, search, seed data,
SEO, accessibility (including an axe scan), security, and desktop geometry.

Browser tests run against a private server with its own database, so the
seeded demo site survives pytest's per-test database flushes.
