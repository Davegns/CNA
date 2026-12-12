# CNA Clone Feature Inventory

This document describes the features observed while visually reviewing Channel NewsAsia pages for the clone. It is implementation guidance for future AI coding agents. It does not define an implementation, and it does not require building the clone now.

## Captured reference set

The live-site review captured 50 full-page screenshots in `screenshots/`. The associated URLs and titles are recorded in `screenshots/manifest.json`.

Capture coverage includes:

- The CNA homepage
- News listing pages for latest news, Singapore, Asia, world, business, sport, lifestyle, and other sections
- Long-form news articles
- CNA Insider stories
- Opinion/commentary
- CNA Explains
- Luxury and lifestyle articles
- Listen/podcast pages
- Watch/video pages
- Interactive and visual-story formats
- Branded-content and advertorial formats

Every captured page was scrolled to the bottom before the full-page screenshot was taken, so page sections below the fold are visible in the reference set.

## 1. Global header and navigation

**Observed behavior**

- A persistent CNA brand and main navigation header appears across the site.
- Primary destinations include News, CNA Insider, Lifestyle, Luxury, and Watch/Listen.
- The navigation supports regional and topical groups such as Singapore, Asia, World, Business, Sport, and Opinion.
- Search and account/login controls are exposed as recognizable header actions.
- Mobile presentation should replace the wide desktop navigation with a compact menu without hiding destination access.

**Implementation guidance**

- Use one shared header layout for every route.
- Make branding, active section, and navigation state responsive to the current route.
- Render sections from a structured navigation configuration rather than hardcoding duplicate markup per page.
- Implement keyboard-operable menu states and visible focus styles.
- Use a sticky or otherwise persistent desktop header if the reference layout does.
- Mobile navigation should close after selection, support Escape, and trap or otherwise manage focus appropriately.

## 2. Search

**Observed behavior**

- Search is available from the global header.
- Search should lead users to a results view with query text, result cards, and topical or date filtering.
- Empty, loading, no-result, and error states are needed for a complete implementation.

**Implementation guidance**

- Submit search with Enter and an explicit search button.
- Preserve the query in the URL so results can be shared or refreshed.
- Implement pagination or infinite loading consistently with the listing component.
- Defer network work safely and prevent stale requests from replacing newer results.
- Escape displayed query text and URL parameters.

## 3. Homepage editorial layout

**Observed behavior**

- The homepage is a dense editorial page assembled from multiple story modules.
- Modules combine a major lead story, side leads, topic sections, latest-news lists, and media-led cards.
- Story hierarchy is communicated through image size, headline size, labels, and placement.
- The layout mixes text-first and image-first presentation without a uniform card height.

**Implementation guidance**

- Model the homepage as an ordered collection of modules rather than one monolithic grid.
- Support module types such as hero lead, lead stack, latest list, horizontal card rail, topic block, video block, and newsletter block.
- Preserve meaningful headline and image hierarchy at mobile sizes.
- Use responsive image sizes and explicit aspect ratios to reduce layout shift.
- Keep article ordering data-driven and make breaking-news or live items removable without layout bugs.

## 4. News listing and section pages

**Observed behavior**

- Section pages use category labels and prominent section titles.
- Listings generally begin with major stories and continue into chronological or editorially ranked cards.
- List items expose headline, summary/deck, category, publish time, and image where applicable.
- Some sections use special tabs or subcategories.

**Implementation guidance**

- Create reusable story-card variants: lead, standard, compact, horizontal, and video.
- Include a stable unique article ID, publication date, category, author, and optional update time in article data.
- Support filtering by subcategory and sorting or pagination as the backing API requires.
- Use semantic list markup for story feeds.
- Keep the most recently published item visually distinct only when the design requires it.

## 5. Breaking news, live updates, and latest-news modules

**Observed behavior**

- Breaking or live information appears more prominently than ordinary cards.
- Latest-news modules present compact, frequently changing headlines.
- Some timestamps communicate relative freshness while other headlines are presented with an exact time.

**Implementation guidance**

- Represent live status explicitly as live, developing, updated, or closed.
- Support inserting and removing urgent items without breaking stable card layouts.
- Update relative timestamps consistently and expose exact timestamps with machine-readable `<time>` elements.
- Make live-update controls accessible and avoid content changes that unexpectedly move keyboard focus.

## 6. Article detail pages

**Observed behavior**

- Article pages contain a category label, headline, deck, byline, publication and update metadata, and a large media area.
- The body uses paragraphs, subheadings, embedded media, pull quotes, images, and links.
- Related stories and topic links appear near or after the article.
- Video-led stories, shorts, visual stories, and podcasts use different presentation shells around the story content.

**Implementation guidance**

- Build article content from typed, ordered blocks: paragraph, heading, image, embed, pull quote, list, and related-content block.
- Sanitize rich text or allow only an explicit block schema to prevent unsafe HTML.
- Render authors and dates from structured metadata.
- Maintain a readable article measure and readable line height.
- Reserve media dimensions before loading and provide meaningful image alternatives.
- Avoid coupling article rendering to one fixed list of block names; allow new media types without a page-wide rewrite.

## 7. Media, video, and watch experiences

**Observed behavior**

- Homepage and listing pages include short-form video cards with duration or play affordances.
- Watch pages and article embeds organize media in channels, programmes, schedules, and individual videos.
- Short videos and external/video-player embeds are prominent in both homepage and news contexts.

**Implementation guidance**

- Use a reusable media-card component with thumbnail, play state, duration, title, and destination.
- Support a shared video player abstraction that can render internal sources or approved embed providers.
- Keep the player keyboard-accessible and expose captions or transcript controls where available.
- Make playback state non-destructive to surrounding scroll position.
- Provide poster/loading states and handle unavailable or restricted media without blank regions.

## 8. Listen and podcast experiences

**Observed behavior**

- Listen pages expose podcast categories and episode lists.
- Episode cards identify programme, title, description, and availability.
- Schedule and all-episodes views support browsing more than a single programme.

**Implementation guidance**

- Model programmes separately from episodes.
- Store episode audio URL, duration, publication date, description, and transcript or show-notes data where available.
- Provide a persistent or accessible audio-player state if the clone implements playback.
- Support programme pages, episode pages, and schedule views using shared route components.

## 9. Topic, tag, and branded navigation

**Observed behavior**

- Articles connect to topics and section destinations.
- CNA Insider, CNA Explains, visual stories, luxury, branded content, and advertorial pages have distinct route families.
- Branded content is visually identifiable but should still have a clear content destination.

**Implementation guidance**

- Use route metadata to identify channel and editorial/branded status.
- Reuse story cards while allowing channel-specific labels and visual treatments.
- Normalize tags and topics into IDs; do not derive links by concatenating display strings.
- Keep sponsored/branded labels explicit and legible.

## 10. Visual stories and interactives

**Observed behavior**

- Visual-story pages use richer media sequences and nontraditional layouts.
- Interactive pages can include charts, timelines, maps, galleries, quizzes, or step-through experiences.
- These experiences differ from conventional article layouts and should remain legible on mobile.

**Implementation guidance**

- Build a separate `visual-story` or `interactive` layout with a conventional fallback.
- Make every visual explanation available as meaningful text or an alternative description.
- Isolate third-party/embed scripts and sandbox when the embed model permits it.
- Avoid fixed full-width page heights that prevent scrolling or force inaccessible zoom behavior.

## 11. Newsletter and subscription prompts

**Observed behavior**

- The site includes newsletter or subscription-style signup areas in pages and sections.
- Calls to action should not obstruct story reading and should retain context.

**Implementation guidance**

- Support inline and modal/panel signup variants from reusable configuration.
- Validate email format locally and render loading, success, duplicate, invalid, and server-error states.
- Confirm consent and provide unsubscribe or privacy information.
- Do not repeat the same prompt excessively within one reading session.
- Store signup state safely and avoid exposing API secrets in client code.

## 12. User account and personalized feed

**Observed behavior**

- Header/account paths include login, profile, and a personalized feed.
- Authenticated experiences should differ from guest state while preserving public content.

**Implementation guidance**

- Keep public news browsing independent of authentication.
- Protect profile and saved-feed routes with route guards.
- Represent auth status through one shared session/provider.
- Include login, logout, expired-session, loading, and unauthenticated states.
- When using a personalized feed, allow explicit topic selection and a clear remove/reset action.

## 13. Sharing and article actions

**Observed behavior**

- Articles expose ways for users to share or save/continue with linked actions.
- Media and article cards expose a destination, and some direct to playback or external story experiences.

**Implementation guidance**

- Provide native-share support when available, with clipboard and platform fallbacks.
- Create stable canonical URLs and correct Open Graph/metadata values.
- Use explicit accessible labels for icon-only controls.
- Return meaningful feedback after copying or saving.

## 14. Related content and recommendations

**Observed behavior**

- Article detail and section pages use related-story blocks to continue reading.
- Recommendations can be based on section, topic, recency, or editorial curation.

**Implementation guidance**

- Represent recommendations as references or story objects, not duplicated article markup.
- Support editor-picked and automatically derived recommendation modules.
- Degrade to recent stories in the same section if a recommendation source is empty.
- Prevent the same article from appearing repeatedly in adjacent modules.

## 15. Footer and secondary destinations

**Observed behavior**

- The footer provides secondary navigation and legal, corporate, policy, and service links.
- It is broad, but it should remain visually separate from editorial content.

**Implementation guidance**

- Create one shared footer route config.
- Include About, Contact, Advertise, Terms, Privacy, and applicable platform-link destinations when present.
- Keep external links identifiable and use safe link attributes where needed.
- Make footer columns collapse into accessible accordion or stacked sections on mobile.

## 16. Advertising and branded placements

**Observed behavior**

- Some ad placeholders or sponsor modules are visible around editorial content.
- Sponsored articles and traditional articles can share visual cards, so labeling matters.

**Implementation guidance**

- Reserve advertisement slots with fixed or configured height where practical.
- Never mix paid content into editorial data without an explicit `contentType` or sponsorship field.
- Provide fallback whitespace, but do not fabricate ad content in development screenshots.
- Keep ad containers isolated from layout-affecting scripts and responsive image calculations.

## 17. Responsive behavior

**Observed behavior**

- Desktop layouts become denser horizontally and more stacked vertically on smaller screens.
- Navigation, card grids, article media, and footer regions all change presentation by viewport.

**Implementation guidance**

- Establish clear breakpoints for mobile, tablet, and desktop.
- Test at least 320 px, 375 px, 768 px, 1024 px, 1440 px, and 1920 px widths.
- Prefer CSS grid and minmax-based layouts over fixed pixel columns.
- Keep primary navigation and article text usable without horizontal scrolling.
- Test full-page capture and infinite-height sections after lazy-loaded content is present.

## 18. Accessibility and semantics

**Observed behavior**

- Interactive controls, links, headings, images, navigation landmarks, and media need consistent semantics across the varied page types.

**Implementation guidance**

- Use semantic `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<aside>`, and `<footer>` regions.
- Maintain a meaningful heading hierarchy per page.
- Add descriptive alt text for editorial images and an empty alt attribute for decorative images.
- Add visible focus states and skip-to-content behavior.
- Ensure all icon-only controls have accessible names.
- Do not rely on color alone for live, sponsored, or updated states.
- Announce only important asynchronous updates, not every background timestamp change.

## 19. Loading, empty, and error states

**Observed behavior**

- A production-quality editorial site must handle slow image/video loads and unavailable content.

**Implementation guidance**

- Render stable skeletons or reserved media geometry while content loads.
- Add per-section empty states rather than blank page regions.
- Distinguish 404/article-unavailable states from server/network failures.
- Retry only retryable requests and preserve partial content if one module fails.
- Keep the global shell visible during section-loading failures.

## 20. Data and content model

**Implementation guidance**

Use shared story data with fields such as:

- `id`
- `slug`
- `title`
- `dek`
- `section`
- `topics`
- `contentType`
- `publishedAt`
- `updatedAt`
- `authors`
- `heroMedia`
- `bodyBlocks`
- `relatedStoryIds`
- `canonicalUrl`
- `sponsored` or `branded`

Use separate models for:

- `Programme`
- `Episode`
- `Video`
- `Interactive`
- `Newsletter`
- `NavigationItem`
- `AdvertisementPlacement`

Keep the source of editorial truth in structured data or a CMS, not in JSX string assembly. Article routes should resolve stories by stable IDs or slugs and should not depend on screen position or card index.

## 21. SEO and share metadata

**Implementation guidance**

- Generate unique title and description metadata for each route.
- Use canonical URLs and Open Graph/Twitter metadata for story and section pages.
- Emit structured article metadata where appropriate.
- Generate or precompute sitemap and robots rules.
- Avoid indexing preview, account, search, and paginated API routes unless intentionally desired.

## 22. Performance

**Implementation guidance**

- Lazy-load below-the-fold images and iframes.
- Use responsive image sources and modern formats.
- Split JavaScript for audio, video, interactive, and account features.
- Cache immutable section and article responses where possible.
- Stream or progressively render homepage modules if framework support exists.
- Avoid oversized third-party scripts blocking core editorial content.
- Reserve layout dimensions for images and embeds to prevent cumulative layout shift.
