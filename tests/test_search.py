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
