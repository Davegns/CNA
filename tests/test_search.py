"""Site search behaviour."""

import pytest

from news.models import StoryPage, Topic

pytestmark = pytest.mark.django_db


def test_se01_results_page_shows_query_and_count(client, html):
    response = client.get("/search/", {"q": "rail"})
    soup = html(response)

    assert "rail" in soup.select_one("input[name=q]").get("value").lower()
    assert "result" in soup.get_text().lower()


def test_se02_only_published_stories_are_returned(client, db):
    from news.models import NewsIndexPage

    draft = StoryPage(
        title="[DEMO] Secret unicorn draft",
        slug="secret-unicorn-draft",
        section=StoryPage.objects.first().section,
    )
    NewsIndexPage.objects.first().add_child(instance=draft)
    draft.live = False
    draft.save()

    body = client.get("/search/", {"q": "unicorn"}).content.decode().lower()
    assert "secret unicorn draft" not in body


def test_se03_drafts_never_appear_in_results(client, html):
    from news.models import NewsIndexPage

    draft = StoryPage(
        title="[DEMO] Hidden draft card",
        slug="hidden-draft-card",
        section=StoryPage.objects.first().section,
    )
    NewsIndexPage.objects.first().add_child(instance=draft)
    draft.live = False
    draft.save()

    soup = html(client.get("/search/", {"q": "Hidden draft card"}))
    assert soup.select(".section-list .card") == []
    assert "No stories matched" in soup.get_text()


def test_se04_empty_query_shows_a_prompt(client, html):
    soup = html(client.get("/search/"))

    assert "Enter a keyword" in soup.get_text()


def test_se05_no_match_shows_a_clear_message(client, html):
    soup = html(client.get("/search/", {"q": "zzz-no-such-story"}))

    assert "No stories matched" in soup.get_text()


def test_se06_query_is_escaped_in_output(client):
    response = client.get("/search/", {"q": "<script>alert(1)</script>"})
    body = response.content.decode()

    assert "<script>alert(1)</script>" not in body
    assert "&lt;script&gt;" in body


def test_se07_results_paginate_at_twelve(client, html):
    soup = html(client.get("/search/", {"q": "DEMO"}))

    assert len(soup.select(".section-list > li")) == 12


def test_se08_topic_filter_narrows_results(client, html):
    topic = Topic.objects.get(slug="singapore")
    soup = html(client.get("/search/", {"topic": topic.slug}))

    assert "Topic:" in soup.get_text()
    assert len(soup.select(".section-list > li")) > 0


def test_se09_query_survives_a_shared_url(client, html):
    first = html(client.get("/search/?q=rail"))
    second = html(client.get("/search/", {"q": "rail"}))

    assert first.select_one("input[name=q]").get("value") == second.select_one("input[name=q]").get("value")


def test_se10_section_names_find_every_story_in_that_section(client, html):
    section_stories = list(
        StoryPage.objects.live().public().filter(section__name="Singapore")
    )
    soup = html(client.get("/search/", {"q": "Singapore"}))

    hrefs = {link["href"] for link in soup.select(".section-list .card-title a")}
    assert {story.url for story in section_stories} <= hrefs
    assert client.get(section_stories[0].url).status_code == 200


def test_se11_partial_words_still_match(client, html):
    soup = html(client.get("/search/", {"q": "singa"}))

    hrefs = {link["href"] for link in soup.select(".section-list .card-title a")}
    assert StoryPage.objects.get(slug="demo-singapore-0").url in hrefs


def test_se12_query_and_topic_filter_combine(client, html):
    topic = Topic.objects.get(slug="singapore")

    response = client.get("/search/", {"q": "singa", "topic": topic.slug})
    soup = html(response)

    assert response.status_code == 200
    assert len(soup.select(".section-list > li")) == 7


def test_se13_pagination_keeps_the_topic_filter(client, html):
    soup = html(client.get("/search/", {"topic": "economy"}))

    next_link = soup.select_one(".pagination a")
    assert next_link is not None
    assert "topic=economy" in next_link["href"]


def test_se14_a_result_card_links_to_the_story(client, html):
    link = html(client.get("/search/", {"q": "rail"})).select_one(".card-title a")
    assert link is not None

    response = client.get(link["href"])
    assert response.status_code == 200
    assert link.get_text(" ", strip=True) in response.content.decode()


def test_se15_header_search_opens_the_clicked_article(browser, demo_server):
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(f"{demo_server}/", wait_until="networkidle")

    page.fill("#site-search", "rail")
    page.press("#site-search", "Enter")
    page.wait_for_url("**/search/?q=rail")

    first_result = page.locator(".card-title a").first
    title = first_result.inner_text().strip()
    first_result.click()
    page.wait_for_load_state("networkidle")

    assert "/news/" in page.url
    assert title in page.inner_text("h1")
    page.close()


@pytest.mark.parametrize("query", ['"', "NEAR(", "-", "*"])
def test_se16_malformed_queries_still_render_results(client, query):
    response = client.get("/search/", {"q": query})

    assert response.status_code == 200
