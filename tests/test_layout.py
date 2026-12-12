"""Layout regression tests.

The homepage must never hide or cut off content. These tests fail if any
element escapes the viewport, is clipped by its own box, or if the stylesheet
reintroduces the masking tricks that hide clipping instead of preventing it.
"""

from pathlib import Path

import pytest

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover - Playwright is optional locally
    sync_playwright = None

BASE_DIR = Path(__file__).resolve().parent.parent
DESKTOP_WIDTHS = [1440, 1366, 1280, 1024]
PAGES = [
    ("home", "/"),
    ("story", "/news/demo-singapore-0/"),
    ("search", "/search/?q=rail"),
]

# Elements that are intentionally hidden from sight but kept for screen readers.
ALLOWED_CLIPPED = ("visually-hidden", "skip-link")

AUDIT_JS = """
() => {
  const vw = document.documentElement.clientWidth;
  const findings = [];

  const describe = (el) => {
    const cls = typeof el.className === "string"
      ? el.className.trim().split(/\\s+/).slice(0, 2).join(".")
      : "";
    return (el.tagName.toLowerCase() + (cls ? "." + cls : "")).slice(0, 60);
  };

  const allowed = (el) => el.closest(".visually-hidden, .skip-link") !== null;

  if (document.documentElement.scrollWidth > vw + 1) {
    findings.push("page scrolls horizontally: " +
      document.documentElement.scrollWidth + " > " + vw);
  }

  for (const el of document.querySelectorAll("body *")) {
    if (allowed(el)) continue;

    const cs = getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    if (rect.width === 0) continue;

    if (rect.right > vw + 1 || rect.left < -1) {
      findings.push(describe(el) + " escapes viewport (" +
        Math.round(rect.left) + ".." + Math.round(rect.right) + ")");
      continue;
    }

    if (cs.overflowX !== "visible" && el.clientWidth > 0 &&
        el.scrollWidth > el.clientWidth + 1) {
      findings.push(describe(el) + " clips horizontally (" +
        el.scrollWidth + " > " + el.clientWidth + ")");
    }

    if (cs.overflowY !== "visible" && el.clientHeight > 0 &&
        el.scrollHeight > el.clientHeight + 1) {
      findings.push(describe(el) + " clips vertically (" +
        el.scrollHeight + " > " + el.clientHeight + ")");
    }

    const parent = el.parentElement;
    if (parent) {
      const pr = parent.getBoundingClientRect();
      if (pr.width > 0 && rect.right > pr.right + 2) {
        findings.push(describe(el) + " overflows " + describe(parent) +
          " by " + Math.round(rect.right - pr.right) + "px");
      }
    }
  }

  return findings;
}
"""


def test_stylesheet_does_not_mask_overflow():
    css = (BASE_DIR / "static" / "css" / "site.css").read_text()

    assert "line-clamp" not in css, "line-clamp hides text instead of wrapping it"
    assert "text-overflow: ellipsis" not in css, "ellipsis hides text"

    body_rule = css.split("body {", 1)[1].split("}", 1)[0]
    assert "overflow-x: hidden" not in body_rule, (
        "body must not hide horizontal overflow; fix the layout instead"
    )


def test_templates_do_not_truncate_editorial_text():
    templates = list((BASE_DIR / "templates").rglob("*.html"))

    offenders = [
        str(path.relative_to(BASE_DIR))
        for path in templates
        if "truncatechars" in path.read_text() or "truncatewords" in path.read_text()
    ]

    assert offenders == [], f"editorial text is truncated in: {offenders}"


def test_no_content_is_clipped(demo_server):
    if sync_playwright is None:
        pytest.skip("Playwright is not installed")

    failures = []

    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - browser not downloaded
            pytest.skip(f"Chromium is not available: {error}")

        for width in DESKTOP_WIDTHS:
            page = browser.new_page(viewport={"width": width, "height": 900})
            for name, path in PAGES:
                page.goto(f"{demo_server}{path}", wait_until="networkidle")
                for finding in page.evaluate(AUDIT_JS):
                    failures.append(f"{width}px {name}: {finding}")
            page.close()
        browser.close()

    assert failures == [], "content is clipped:\n" + "\n".join(failures)


# --- Browser-measured geometry -------------------------------------------

VIEWPORTS = [1440, 1280, 1024, 768, 375]


@pytest.fixture
def browser():
    if sync_playwright is None:
        pytest.skip("Playwright is not installed")

    with sync_playwright() as playwright:
        try:
            instance = playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - browser not downloaded
            pytest.skip(f"Chromium is not available: {error}")
        yield instance
        instance.close()


def _open(browser, base_url, width=1440, **context):
    page = browser.new_page(viewport={"width": width, "height": 900}, **context)
    page.goto(f"{base_url}/", wait_until="networkidle")
    return page


def test_fl04_no_horizontal_scroll_at_any_supported_width(browser, demo_server):
    offenders = []

    for width in VIEWPORTS:
        page = _open(browser, demo_server, width)
        metrics = page.evaluate(
            "() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]"
        )
        page.close()
        if metrics[0] > metrics[1] + 1:
            offenders.append(f"{width}px: {metrics[0]} > {metrics[1]}")

    assert offenders == [], "; ".join(offenders)


def test_fl01_desktop_container_is_1280_inside_1440(browser, demo_server):
    page = _open(browser, demo_server, 1440)
    width = page.evaluate(
        "() => Math.round(document.querySelector('.band-grid').getBoundingClientRect().width)"
    )
    page.close()

    assert width == 1280


def test_fl02_modules_use_a_48px_vertical_rhythm(browser, demo_server):
    page = _open(browser, demo_server)
    padding = page.evaluate(
        "() => getComputedStyle(document.querySelector('section.module')).paddingTop"
    )
    page.close()

    assert padding == "48px"


def test_fl03_images_keep_their_aspect_ratios(browser, demo_server):
    page = _open(browser, demo_server)
    ratios = page.evaluate(
        """() => {
            const ratio = (selector) => {
                const img = document.querySelector(selector);
                if (!img) return null;
                const r = img.getBoundingClientRect();
                return r.width / r.height;
            };
            return {
                hero: ratio('.hero-lead img'),
                card: ratio('.card--standard .card-media img'),
                podcast: ratio('.podcast-card img'),
            };
        }"""
    )
    page.close()

    assert round(ratios["hero"], 2) == round(16 / 9, 2)
    assert round(ratios["card"], 2) == round(4 / 3, 2)
    assert round(ratios["podcast"], 2) == 1.0


def test_fl06_modules_stack_below_1024(browser, demo_server):
    page = _open(browser, demo_server, 1024)
    stacked = page.evaluate(
        """() => {
            const hero = document.querySelector('.hero-lead').getBoundingClientRect();
            const rail = document.querySelector('.short-rail').getBoundingClientRect();
            return rail.top >= hero.bottom - 1;
        }"""
    )
    page.close()

    assert stacked is True


def test_fl07_page_works_without_javascript(browser, demo_server):
    page = _open(browser, demo_server, 1440, java_script_enabled=False)
    nav_links = page.locator(".primary-nav a").count()
    cards = page.locator(".card").count()
    page.close()

    assert nav_links == 6
    assert cards > 10


def test_fl08_hero_loads_eagerly_and_below_fold_is_lazy(browser, demo_server):
    page = _open(browser, demo_server)
    flags = page.evaluate(
        """() => {
            const hero = document.querySelector('.hero-lead img');
            const lazy = [...document.querySelectorAll('.card-media img')]
                .map(img => img.getAttribute('loading'));
            return {hero: hero.getAttribute('loading'), lazy};
        }"""
    )
    page.close()

    assert flags["hero"] != "lazy"
    assert "lazy" in flags["lazy"]


def test_fl09_images_reserve_their_dimensions(browser, demo_server):
    page = _open(browser, demo_server)
    missing = page.evaluate(
        """() => [...document.querySelectorAll('img')]
            .filter(img => !img.getAttribute('width') || !img.getAttribute('height'))
            .map(img => img.getAttribute('src'))"""
    )
    page.close()

    assert missing == []


def test_ps02_layout_shift_stays_under_the_budget(browser, demo_server):
    page = _open(browser, demo_server)
    cls = page.evaluate(
        """() => new Promise(resolve => {
            let total = 0;
            new PerformanceObserver(list => {
                for (const entry of list.getEntries()) {
                    if (!entry.hadRecentInput) total += entry.value;
                }
            }).observe({type: 'layout-shift', buffered: true});
            setTimeout(() => resolve(total), 1200);
        })"""
    )
    page.close()

    assert cls < 0.1


def test_h05_header_controls_are_not_clipped_at_1440(browser, demo_server):
    page = _open(browser, demo_server, 1440)
    geometry = page.evaluate(
        """() => {
            const box = (sel) => {
                const el = document.querySelector(sel);
                const r = el.getBoundingClientRect();
                return {left: r.left, right: r.right, bottom: r.bottom, top: r.top};
            };
            return {
                viewport: document.documentElement.clientWidth,
                brand: box('.brand'),
                search: box('.header-search'),
                nav: box('.primary-nav'),
                header: box('.site-header'),
            };
        }"""
    )
    page.close()

    assert geometry["brand"]["right"] < geometry["search"]["left"]
    assert geometry["search"]["right"] <= geometry["viewport"]
    assert geometry["nav"]["right"] <= geometry["viewport"]


def test_h08_header_is_sticky(browser, demo_server):
    page = _open(browser, demo_server)
    position = page.evaluate(
        "() => getComputedStyle(document.querySelector('.site-header')).position"
    )
    page.close()

    assert position == "sticky"


def test_sr02_rail_sits_beside_the_hero_on_desktop(browser, demo_server):
    page = _open(browser, demo_server, 1440)
    beside = page.evaluate(
        """() => {
            const hero = document.querySelector('.hero-lead').getBoundingClientRect();
            const rail = document.querySelector('.short-rail').getBoundingClientRect();
            return rail.left >= hero.right - 1 && Math.abs(rail.top - hero.top) < 5;
        }"""
    )
    page.close()

    assert beside is True


def test_ft03_footer_is_fully_visible_at_1440(browser, demo_server):
    page = _open(browser, demo_server, 1440)
    page.locator(".site-footer").scroll_into_view_if_needed()
    geometry = page.evaluate(
        """() => {
            const vw = document.documentElement.clientWidth;
            const footer = document.querySelector('.site-footer');
            const overflowing = [...footer.querySelectorAll('*')]
                .filter(el => el.getBoundingClientRect().right > vw + 1).length;
            return {overflowing, bottom: footer.getBoundingClientRect().bottom};
        }"""
    )
    page.close()

    assert geometry["overflowing"] == 0
    assert geometry["bottom"] > 0


def test_dm03_discover_chips_stay_inside_the_page(browser, demo_server):
    page = _open(browser, demo_server, 1440)
    overflow = page.evaluate(
        """() => {
            const list = document.querySelector('.chip-list').getBoundingClientRect();
            return [...document.querySelectorAll('.chip')]
                .filter(chip => chip.getBoundingClientRect().right > list.right + 1).length;
        }"""
    )
    page.close()

    assert overflow == 0


def test_tr03_trending_never_scrolls_sideways(browser, demo_server):
    page = _open(browser, demo_server, 1440)
    metrics = page.evaluate(
        """() => {
            const river = document.querySelector('.river');
            return [river.scrollWidth, river.clientWidth];
        }"""
    )
    page.close()

    assert metrics[0] <= metrics[1] + 1
