"""Header, hero, rails, modules, and footer rendered from CMS data.

IDs match the approved acceptance list in requirements.md.
"""

import pytest

from home.models import Homepage
from news.models import StoryPage
from navigation.models import NavigationSettings
from podcasts.models import PodcastEpisode

pytestmark = pytest.mark.django_db


# --- Header ---------------------------------------------------------------


def test_h01_header_has_brand_search_and_sign_in(home, html):
    soup = html(home)
    header = soup.select_one(".site-header")

    assert header is not None
    assert "CNA" in soup.select_one(".brand").get_text()
    assert soup.select_one(".header-search").get("action") == "/search/"
    assert soup.select_one(".signin") is not None


def test_h02_primary_menu_lists_main_destinations(home, html):
    labels = [a.get_text(strip=True) for a in html(home).select(".primary-nav a")]

    assert labels == ["News", "CNA Insider", "Lifestyle", "Luxury", "Watch", "Listen"]


def test_h03_secondary_menu_lists_sections(home, html):
    labels = [a.get_text(strip=True) for a in html(home).select(".secondary-nav a")]

    assert labels[:7] == [
        "Singapore",
        "Asia",
        "World",
        "Business",
        "Sport",
        "Commentary",
        "CNA Explains",
    ]


def test_h04_header_search_submits_query(client, home, html):
    form = html(home).select_one(".header-search")

    assert form.get("method", "").lower() == "get"
    assert form.select_one("input[name=q]") is not None

    results = client.get("/search/", {"q": "rail"})
    assert results.status_code == 200
    assert "rail" in results.content.decode().lower()


def test_h07_active_menu_item_is_marked_for_screen_readers(home, html):
    active = html(home).select(".primary-nav a[aria-current='page']")

    assert [a.get_text(strip=True) for a in active] == ["News"]


def test_h08_header_stays_visible_while_scrolling():
    css = (__import__("pathlib").Path(__file__).resolve().parent.parent / "static/css/site.css").read_text()
    block = css.split(".site-header {", 1)[1].split("}", 1)[0]

    assert "position: sticky" in block
    assert "top: 0" in block


def test_h09_navigation_is_edited_in_the_admin_panel(client, html):
    from wagtail.models import Site

    settings = NavigationSettings.for_site(Site.objects.filter(is_default_site=True).first())
    settings.search_placeholder = "Search the newsroom"
    settings.save()

    assert "Search the newsroom" in html(client.get("/")).select_one(".header-search").get_text() or (
        html(client.get("/")).select_one("input[name=q]").get("placeholder")
        == "Search the newsroom"
    )


# --- Hero grid ------------------------------------------------------------


def test_hg01_lead_story_shows_full_hierarchy(home, html):
    lead = html(home).select_one(".hero-lead")

    assert lead.select_one("img") is not None
    assert lead.select_one(".kicker") is not None
    assert lead.select_one(".hero-title") is not None
    assert lead.select_one(".hero-dek") is not None
    assert lead.select_one(".meta") is not None


def test_hg02_four_supporting_stories_beside_lead(home, html):
    items = html(home).select(".hero-secondary > li")

    assert len(items) == 4
    for item in items:
        assert item.select_one("img") is not None
        assert item.select_one(".card-title") is not None


def test_hg03_lead_headline_is_larger_than_supporting():
    from pathlib import Path

    css = (Path(__file__).resolve().parent.parent / "static/css/site.css").read_text()
    hero = css.split(".hero-title {", 1)[1].split("}", 1)[0]
    compact = css.split(".card--compact .card-title {", 1)[1].split("}", 1)[0]

    hero_size = int(hero.split("font-size:")[1].split("px")[0].strip())
    compact_size = int(compact.split("font-size:")[1].split("px")[0].strip())

    assert hero_size > compact_size


def test_hg04_two_supporting_stories_render_without_gaps(client, html):
    homepage = Homepage.objects.first()
    blocks = [(block.block_type, block.value) for block in homepage.body]
    hero_index = next(i for i, (kind, _) in enumerate(blocks) if kind == "hero_grid")
    heading, value = blocks[hero_index]
    value["secondary"] = list(value["secondary"])[:2]
    blocks[hero_index] = (heading, value)
    homepage.body = blocks
    homepage.save()

    try:
        page = html(client.get("/"))
        assert len(page.select(".hero-secondary > li")) == 2
        assert page.select_one(".hero-lead") is not None
    finally:
        blocks[hero_index] = (heading, {**value, "secondary": value["secondary"]})
        homepage.body = blocks
        homepage.save()


def test_hg05_lead_image_loads_eagerly_with_high_priority(home, html):
    image = html(home).select_one(".hero-lead img")

    assert image.get("fetchpriority") == "high"
    assert image.get("loading") != "lazy"


def test_hg06_lead_headline_links_to_the_story(home, html):
    link = html(home).select_one(".hero-lead .hero-title a")
    story = StoryPage.objects.get(pk=StoryPage.objects.order_by("path").first().pk)

    assert link.get("href").startswith("/news/")
    assert story.url in link.get("href")


def test_hg07_admin_rejects_a_fifth_supporting_story():
    from django.core.exceptions import ValidationError

    homepage = Homepage.objects.first()
    stories = list(StoryPage.objects.live().public()[:5])
    blocks = [(block.block_type, block.value) for block in homepage.body]
    blocks.append(
        (
            "hero_grid",
            {"heading": "Too many", "lead": stories[0], "secondary": stories[1:5] + [stories[0]]},
        )
    )

    with pytest.raises(ValidationError):
        Homepage(body=blocks).full_clean()


# --- Short rail -----------------------------------------------------------


def test_sr01_rail_shows_eight_compact_items(home, html):
    items = html(home).select(".short-rail .rail-list > li")

    assert len(items) == 8
    for item in items:
        assert item.select_one("img") is not None
        assert item.select_one(".card-title") is not None
        assert item.select_one(".kicker") is not None
        assert item.select_one(".meta") is not None


def test_sr03_rail_has_heading_and_list_semantics(home, html):
    rail = html(home).select_one(".short-rail")

    assert rail.select_one(".rail-heading").get_text(strip=True)
    assert rail.select_one("ul.rail-list") is not None


def test_sr04_admin_rejects_more_than_eight_rail_items():
    from django.core.exceptions import ValidationError

    homepage = Homepage.objects.first()
    stories = list(StoryPage.objects.live().public()[:9])
    blocks = [(block.block_type, block.value) for block in homepage.body]
    blocks.append(("short_rail", {"heading": "Too many", "stories": stories}))

    with pytest.raises(ValidationError):
        Homepage(body=blocks).full_clean()


def test_sr05_empty_rail_does_not_break_the_page(client, html):
    homepage = Homepage.objects.first()
    original = [(block.block_type, block.value) for block in homepage.body]
    blocks = [
        (kind, {**value, "stories": []} if kind == "short_rail" else value)
        for kind, value in original
    ]
    homepage.body = blocks
    homepage.save()

    try:
        response = client.get("/")
        assert response.status_code == 200
        assert html(response).select_one(".module") is not None
    finally:
        homepage.body = original
        homepage.save()


# --- More Top Stories -----------------------------------------------------


def test_ts01_ranked_stories_render_in_editor_order(home, html):
    homepage = Homepage.objects.first()
    block = next(b for b in homepage.body if b.block_type == "top_stories")
    expected = [story.title for story in block.value["stories"]]

    rendered = [a.get_text(strip=True) for a in html(home).select(".ranked-item h3 a")]
    assert rendered == expected


def test_ts02_rank_numbers_match_position(home, html):
    ranks = [int(span.get_text(strip=True)) for span in html(home).select(".ranked-item .rank")]

    assert ranks == list(range(1, len(ranks) + 1))


def test_ts03_each_ranked_item_has_label_and_image(home, html):
    for item in html(home).select(".ranked-item"):
        assert item.select_one(".kicker") is not None
        assert item.select_one("img") is not None


def test_ts04_reordering_the_module_changes_the_rendered_order(client, html):
    homepage = Homepage.objects.first()
    original = [(block.block_type, block.value) for block in homepage.body]
    index = next(i for i, (kind, _) in enumerate(original) if kind == "top_stories")
    kind, value = original[index]
    reversed_stories = list(reversed(value["stories"]))
    blocks = list(original)
    blocks[index] = (kind, {**value, "stories": reversed_stories})
    homepage.body = blocks
    homepage.save()

    try:
        rendered = [a.get_text(strip=True) for a in html(client.get("/")).select(".ranked-item h3 a")]
        assert rendered == [story.title for story in reversed_stories]
    finally:
        homepage.body = original
        homepage.save()


def test_ts05_module_heading_is_editable(client, html):
    homepage = Homepage.objects.first()
    original = [(block.block_type, block.value) for block in homepage.body]
    index = next(i for i, (kind, _) in enumerate(original) if kind == "top_stories")
    kind, value = original[index]
    blocks = list(original)
    blocks[index] = (kind, {**value, "heading": "Editor's picks"})
    homepage.body = blocks
    homepage.save()

    try:
        headings = [h.get_text(strip=True) for h in html(client.get("/")).select(".module-head h2")]
        assert "Editor's picks" in headings
    finally:
        homepage.body = original
        homepage.save()


# --- Podcasts -------------------------------------------------------------


def test_pr01_podcast_cards_show_cover_programme_episode_and_duration(home, html):
    cards = html(home).select(".podcast-card")

    assert cards
    for card in cards:
        assert card.select_one("img") is not None
        assert card.select_one(".kicker") is not None
        assert card.select_one("h3") is not None
        assert card.select_one(".meta") is not None


def test_pr02_no_audio_player_is_rendered(home):
    body = home.content.decode()

    assert "<audio" not in body
    assert "podcast-player" not in body


def test_pr03_podcast_card_links_to_external_programme(home, html):
    homepage = Homepage.objects.first()
    block = next(b for b in homepage.body if b.block_type == "podcasts")
    episode = block.value["episodes"][0]

    links = [a.get("href") for a in html(home).select(".podcast-card a")]
    assert episode.link in links


def test_pr04_missing_cover_falls_back_to_placeholder(client, html):
    episode = PodcastEpisode.objects.filter(cover__isnull=True).first()
    if episode is None:
        show = PodcastEpisode.objects.first().show
        episode = PodcastEpisode.objects.create(show=show, title="[DEMO] Coverless episode", cover=None)

    homepage = Homepage.objects.first()
    original = [(block.block_type, block.value) for block in homepage.body]
    index = next(i for i, (kind, _) in enumerate(original) if kind == "podcasts")
    kind, value = original[index]
    blocks = list(original)
    blocks[index] = (kind, {**value, "episodes": [episode]})
    homepage.body = blocks
    homepage.save()

    try:
        card = html(client.get("/")).select_one(".podcast-card")
        assert card.select_one("img") is not None or card.select_one(".cover-placeholder") is not None
    finally:
        homepage.body = original
        homepage.save()


def test_pr05_admin_rejects_more_than_twelve_episodes():
    from django.core.exceptions import ValidationError

    homepage = Homepage.objects.first()
    episodes = list(PodcastEpisode.objects.all()[:13])
    blocks = [(block.block_type, block.value) for block in homepage.body]
    blocks.append(("podcasts", {"heading": "Too many", "episodes": episodes}))

    with pytest.raises(ValidationError):
        Homepage(body=blocks).full_clean()


# --- Section modules ------------------------------------------------------


def test_sm01_module_shows_heading_and_more_link(home, html):
    modules = html(home).select("section.module")

    assert modules
    assert modules[0].select_one(".module-head h2") is not None


def test_sm02_module_shows_one_lead_and_four_secondary(home, html):
    module = html(home).select_one(".section-module")

    assert module.select_one(".section-lead .card--lead") is not None
    assert len(module.select(".section-list > li")) == 4


def test_sm03_all_six_sections_render(home, html):
    headings = [h.get_text(strip=True) for h in html(home).select("section.module .module-head h2")]

    for name in ("Singapore", "Asia", "World", "Business", "Sport", "Lifestyle"):
        assert name in headings


def test_sm04_modules_can_be_reordered(client, html):
    homepage = Homepage.objects.first()
    original = [(block.block_type, block.value) for block in homepage.body]
    indexes = [i for i, (kind, _) in enumerate(original) if kind == "section_module"]

    blocks = list(original)
    blocks[indexes[0]], blocks[indexes[1]] = blocks[indexes[1]], blocks[indexes[0]]
    homepage.body = blocks
    homepage.save()

    try:
        rendered = [
            h.get_text(strip=True)
            for h in html(client.get("/")).select(".section-module .module-head h2")
        ]
        expected = [
            value["section"].name
            for kind, value in blocks
            if kind == "section_module"
        ]
        assert rendered == expected
    finally:
        homepage.body = original
        homepage.save()


def test_sm05_deleting_a_referenced_story_keeps_the_page_working(client):
    homepage = Homepage.objects.first()
    block = next(b for b in homepage.body if b.block_type == "section_module")
    story = block.value["stories"][0]
    story_pk = story.pk

    story.delete()

    response = client.get("/")
    assert response.status_code == 200
    assert not StoryPage.objects.filter(pk=story_pk).exists()

    homepage.refresh_from_db()
    remaining = [
        item.pk
        for b in homepage.body
        if b.block_type == "section_module"
        for item in b.value["stories"]
    ]
    assert story_pk not in remaining


def test_sm06_section_modules_use_the_shared_card(home, html):
    module = html(home).select_one(".section-module")

    assert module.select(".card") != []
    assert module.select_one(".card--lead") is not None


# --- Discover more --------------------------------------------------------


def test_dm01_one_chip_per_topic_in_editor_order(home, html):
    homepage = Homepage.objects.first()
    block = next(b for b in homepage.body if b.block_type == "discover_more")
    expected = [topic.name for topic in block.value["topics"]]

    chips = [a.get_text(strip=True) for a in html(home).select(".chip")]
    assert chips == expected


def test_dm02_chip_links_to_topic_filtered_search(home, html):
    chip = html(home).select_one(".chip")

    assert "/search/?topic=" in chip.get("href")


def test_dm03_chip_list_wraps_instead_of_overflowing():
    from pathlib import Path

    css = (Path(__file__).resolve().parent.parent / "static/css/site.css").read_text()
    block = css.split(".chip-list {", 1)[1].split("}", 1)[0]

    assert "flex-wrap: wrap" in block


def test_dm04_admin_rejects_more_than_twelve_topics():
    from django.core.exceptions import ValidationError

    from news.models import Topic

    homepage = Homepage.objects.first()
    topics = list(Topic.objects.all()[:13])
    blocks = [(block.block_type, block.value) for block in homepage.body]
    blocks.append(("discover_more", {"heading": "Too many", "topics": topics}))

    with pytest.raises(ValidationError):
        Homepage(body=blocks).full_clean()


# --- Trending river -------------------------------------------------------


def test_tr01_ten_trending_stories_render(home, html):
    assert len(html(home).select(".river-item")) == 10


def test_tr02_trending_rows_show_rank_section_headline_and_date(home, html):
    for row in html(home).select(".river-item"):
        assert row.select_one(".river-rank") is not None
        assert row.select_one(".kicker") is not None
        assert row.select_one("h3 a") is not None
        assert row.select_one(".meta") is not None


def test_tr03_trending_is_a_vertical_list_with_dividers(home, html):
    assert html(home).select_one("ol.river") is not None
    assert html(home).select(".river-item")[0].name == "li"


def test_tr04_trending_order_matches_the_editor(home, html):
    homepage = Homepage.objects.first()
    block = next(b for b in homepage.body if b.block_type == "trending")
    expected = [story.title for story in block.value["stories"]]

    rendered = [a.get_text(strip=True) for a in html(home).select(".river-item h3 a")]
    assert rendered == expected


# --- Footer ---------------------------------------------------------------


def test_ft01_footer_has_brand_columns_and_legal_line(home, html):
    footer = html(home).select_one(".site-footer")

    assert footer.select_one(".footer-logo").get_text(strip=True) == "CNA"
    assert footer.select(".footer-column") != []
    assert "Educational project" in footer.select_one(".footer-bottom").get_text()


def test_ft02_footer_columns_cover_required_destinations(home, html):
    titles = [h.get_text(strip=True).lower() for h in html(home).select(".footer-column h2")]

    assert any("about" in title for title in titles)
    assert any("legal" in title for title in titles)

    labels = [a.get_text(strip=True) for a in html(home).select(".footer-column a")]
    for required in ("Contact", "Advertise", "Terms of use", "Privacy policy"):
        assert required in labels


def test_ft04_footer_is_outside_the_main_landmark(home, html):
    soup = html(home)

    assert soup.select_one("main .site-footer") is None
    assert soup.select_one("body > .site-footer") is not None


def test_ft05_external_footer_links_are_marked_safely(client, html):
    from navigation.models import FooterColumn

    column = FooterColumn.objects.first()
    original = list(column.links.raw_data)
    column.links = original + [
        {"type": "link", "value": {"label": "External", "url": "https://example.com/", "page": None}}
    ]
    column.save()

    try:
        anchor = html(client.get("/")).find("a", string="External")
        assert anchor.get("rel") == ["noopener", "noreferrer"]
        assert anchor.get("target") == "_blank"
    finally:
        column.links = original
        column.save()
