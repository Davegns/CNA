"""The content model behind the homepage."""

import pytest

from home.models import Homepage
from navigation.models import FooterColumn, NavItem, NavigationSettings
from news.models import Author, Section, StoryPage, Topic
from podcasts.models import PodcastEpisode, PodcastShow

pytestmark = pytest.mark.django_db


def test_md01_story_stores_every_editorial_field():
    story = StoryPage.objects.live().public().first()

    assert story.title
    assert story.slug
    assert story.dek
    assert story.section_id
    assert story.hero_image_id
    assert story.hero_image_alt
    assert story.first_published_at
    assert story.topics.exists()
    assert story.authors.exists()
    assert story.body is not None


def test_md02_sections_topics_and_authors_are_shared_records():
    section = Section.objects.first()
    topic = Topic.objects.first()
    author = Author.objects.first()

    assert section.stories.count() > 1
    assert StoryPage.objects.filter(topics=topic).count() > 1
    assert StoryPage.objects.filter(authors=author).count() > 1


def test_md03_shows_and_episodes_are_separate_linked_records():
    show = PodcastShow.objects.first()

    assert show.episodes.count() > 1
    assert PodcastEpisode.objects.filter(show=show).exists()


def test_md04_homepage_stores_ordered_module_blocks():
    homepage = Homepage.objects.first()
    kinds = [block.block_type for block in homepage.body]

    assert kinds[0] == "hero_grid"
    assert kinds[-1] == "trending"
    assert "top_stories" in kinds


def test_md05_navigation_and_footer_are_editable_records():
    assert NavItem.objects.filter(menu="primary").exists()
    assert NavItem.objects.filter(menu="secondary").exists()
    assert FooterColumn.objects.exists()
    assert NavigationSettings.objects.exists()


def test_md06_body_only_accepts_known_block_types():
    from news.blocks import StoryBodyBlock

    block_names = set(StoryBodyBlock().child_blocks)

    assert block_names == {"paragraph", "heading", "quote", "image"}
