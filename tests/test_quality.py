"""Accessibility and SEO quality gates.

Browser-based checks run against the live test server; the rest read the
rendered HTML.
"""

import json
from pathlib import Path

import pytest

from news.models import StoryPage

pytestmark = pytest.mark.django_db

BASE_DIR = Path(__file__).resolve().parent.parent
AXE_JS = (BASE_DIR / "tests" / "vendor" / "axe.min.js").read_text()


# --- Accessibility --------------------------------------------------------


def test_ac01_pages_use_landmarks(home, html):
    soup = html(home)

    assert soup.select_one("header.site-header") is not None
    assert soup.select_one("main#main") is not None
    assert soup.select_one("footer.site-footer") is not None
    assert len(soup.select("nav[aria-label]")) >= 2


def test_ac02_single_h1_and_ordered_headings(client, html):
    for path in ("/", StoryPage.objects.live().public().first().url):
        soup = html(client.get(path))

        h1s = soup.select("h1")
        assert len(h1s) == 1, f"{path} has {len(h1s)} h1 elements"

        levels = [int(h.name[1]) for h in soup.select("h1, h2, h3, h4")]
        assert levels[0] == 1
        for previous, current in zip(levels, levels[1:]):
            assert current - previous <= 1


def test_ac03_skip_link_targets_main(home, html):
    skip = html(home).select_one(".skip-link")

    assert skip is not None
    assert skip.get("href") == "#main"


def test_ac04_focus_is_visible():
    css = (BASE_DIR / "static" / "css" / "site.css").read_text()

    assert ":focus-visible" in css
    assert "outline:" in css.split(":focus-visible", 1)[1].split("}", 1)[0]


def test_ac05_editorial_images_have_alt_text(client, html):
    for path in ("/", StoryPage.objects.live().public().first().url):
        for image in html(client.get(path)).select("img"):
            assert image.has_attr("alt"), f"missing alt on {image}"


def test_ac06_icon_only_controls_have_names(home, html):
    soup = html(home)

    for button in soup.select("button"):
        has_text = bool(button.get_text(strip=True))
        has_label = button.has_attr("aria-label") or button.has_attr("title")
        assert has_text or has_label


def test_ac08_labels_are_readable_not_colour_only(home, html):
    soup = html(home)
    kickers = soup.select(".kicker")

    assert kickers
    for kicker in kickers:
        assert kicker.get_text(strip=True)


def test_ac07_axe_reports_no_serious_violations(demo_server):
    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(f"{demo_server}/", wait_until="networkidle")
        page.add_script_tag(content=AXE_JS)
        results = page.evaluate(
            "() => axe.run(document, {resultTypes: ['violations']})"
        )
        browser.close()

    serious = [
        {
            "id": violation["id"],
            "impact": violation["impact"],
            "targets": [node["target"] for node in violation["nodes"]],
        }
        for violation in results["violations"]
        if violation["impact"] in ("serious", "critical")
    ]

    assert serious == [], json.dumps(serious, indent=2)


# --- SEO ------------------------------------------------------------------


def test_ps04_every_page_has_title_and_description(client, html):
    story = StoryPage.objects.live().public().first()

    for path in ("/", story.url, "/search/?q=rail"):
        soup = html(client.get(path))
        assert soup.title.get_text(strip=True)
        assert soup.select_one("meta[name=description]") is not None


def test_ps05_canonical_and_open_graph_tags(client, html):
    story = StoryPage.objects.live().public().first()
    soup = html(client.get(story.url))

    assert soup.select_one("link[rel=canonical]") is not None
    assert soup.select_one("meta[property='og:title']").get("content")
    assert soup.select_one("meta[property='og:url']").get("content")
    assert soup.select_one("meta[property='og:type']").get("content") == "article"


def test_ps06_story_pages_emit_news_article_structured_data(client, html):
    story = StoryPage.objects.live().public().first()
    soup = html(client.get(story.url))

    script = soup.find("script", id="story-structured-data")
    assert script is not None

    data = json.loads(script.string)
    assert data["@type"] == "NewsArticle"
    assert data["headline"] == story.title
    assert data["url"].endswith(story.url)
    assert data["datePublished"]
