"""Editorial rules that protect page quality and layout integrity."""

import pytest
from django.core.exceptions import ValidationError

from home.models import Homepage
from news.models import StoryPage
from news.publishing import publishing_blockers

pytestmark = pytest.mark.django_db


def _story(**overrides):
    values = {
        "title": "[DEMO] Rule check story",
        "slug": "rule-check-story",
        "section": StoryPage.objects.first().section,
        "hero_image": StoryPage.objects.first().hero_image,
        "hero_image_alt": "A described image",
    }
    values.update(overrides)
    return StoryPage(**values)


def test_cr01_publish_requires_the_essential_fields():
    problems = publishing_blockers(StoryPage(title="[DEMO] Empty", slug="empty"))

    assert "Choose a section for this story." in problems
    assert "Add a lead image." in problems


def test_cr01_alt_text_is_required_for_a_lead_image():
    story = _story(hero_image_alt="")

    assert publishing_blockers(story) == [
        "Describe the lead image so screen-reader users know what it shows."
    ]


def test_cr01_complete_story_has_no_blockers():
    assert publishing_blockers(_story()) == []


def test_cr02_module_cannot_go_below_its_minimum():
    homepage = Homepage.objects.first()
    blocks = [(block.block_type, block.value) for block in homepage.body]
    blocks.append(("short_rail", {"heading": "Empty rail", "stories": []}))

    with pytest.raises(ValidationError):
        Homepage(body=blocks).full_clean()


def test_cr03_module_cannot_go_above_its_maximum():
    homepage = Homepage.objects.first()
    stories = list(StoryPage.objects.live().public()[:13])
    blocks = [(block.block_type, block.value) for block in homepage.body]
    blocks.append(("trending", {"heading": "Too many", "stories": stories}))

    with pytest.raises(ValidationError):
        Homepage(body=blocks).full_clean()


def test_cr04_homepage_keeps_no_reference_to_a_deleted_story():
    homepage = Homepage.objects.first()
    block = next(b for b in homepage.body if b.block_type == "section_module")
    story = block.value["stories"][0]
    story_id = story.id

    story.delete()
    homepage.refresh_from_db()

    for candidate in homepage.body:
        value = candidate.value
        for field in ("stories", "secondary"):
            for item in value.get(field, []) or []:
                assert getattr(item, "pk", None) != story_id
        assert getattr(value.get("lead"), "pk", None) != story_id


def test_cr05_editor_text_appears_on_the_site_without_code_changes(client):
    story = StoryPage.objects.live().public().first()
    story.dek = "A summary written by an editor, not a developer."
    story.save_revision().publish()

    assert "A summary written by an editor" in client.get("/").content.decode()


def test_cr06_explicit_order_survives_save_reload_and_republish(client):
    homepage = Homepage.objects.first()
    original = [(block.block_type, block.value) for block in homepage.body]
    index = next(i for i, (kind, _) in enumerate(original) if kind == "trending")
    kind, value = original[index]
    stories = list(value["stories"])
    reordered = list(reversed(stories))
    blocks = list(original)
    blocks[index] = (kind, {**value, "stories": reordered})
    homepage.body = blocks

    homepage.save()
    homepage.save_revision().publish()
    homepage.refresh_from_db()

    saved = [story.pk for story in next(b for b in homepage.body if b.block_type == "trending").value["stories"]]
    assert saved == [story.pk for story in reordered]

    rendered = [
        a["href"]
        for a in __import__("bs4").BeautifulSoup(client.get("/").content, "html.parser").select(".river-item h3 a")
    ]
    assert rendered == [story.url for story in reordered]

    homepage.body = original
    homepage.save()
