"""The seeded demo site used for development and testing."""

import pytest
from django.core.management import call_command

from home.models import Homepage
from navigation.models import FooterColumn, NavItem, NavigationSettings
from news.models import StoryPage
from podcasts.models import PodcastEpisode, PodcastShow

pytestmark = pytest.mark.django_db


def test_sd01_seed_creates_the_full_demo_site():
    assert StoryPage.objects.count() == 40
    assert PodcastShow.objects.count() == 6
    assert PodcastEpisode.objects.count() == 18
    assert Homepage.objects.count() == 1
    assert NavItem.objects.exists()
    assert FooterColumn.objects.exists()
    assert NavigationSettings.objects.exists()


def test_sd02_every_seeded_headline_is_labelled_demo():
    assert StoryPage.objects.exclude(title__startswith="[DEMO]").count() == 0


def test_sd03_running_the_seed_again_creates_no_duplicates():
    before = StoryPage.objects.count()
    call_command("seed_demo_content", verbosity=0)

    assert StoryPage.objects.count() == before


def test_sd04_purge_rebuilds_cleanly():
    call_command("seed_demo_content", purge=True, verbosity=0)

    assert StoryPage.objects.count() == 40
    assert Homepage.objects.count() == 1


def test_sd05_seeded_images_are_local_files():
    story = StoryPage.objects.live().public().first()

    assert story.hero_image.file.name.startswith("original_images/")
    assert "channelnewsasia.com" not in story.hero_image.file.url


def test_sd06_seed_provides_a_local_admin_account():
    from django.contrib.auth.models import User

    assert User.objects.filter(username="admin", is_superuser=True).exists()


def test_sd07_prune_renditions_drops_records_whose_files_are_gone():
    from wagtail.images import get_image_model

    image = get_image_model().objects.first()
    rendition = image.get_rendition("fill-120x80")
    rendition.file.storage.delete(rendition.file.name)
    assert not rendition.file.storage.exists(rendition.file.name)

    call_command("prune_renditions", verbosity=0)

    Rendition = get_image_model().get_rendition_model()
    assert not Rendition.objects.filter(pk=rendition.pk).exists()

    image = get_image_model().objects.get(pk=image.pk)
    regenerated = image.get_rendition("fill-120x80")
    assert regenerated.file.storage.exists(regenerated.file.name)
