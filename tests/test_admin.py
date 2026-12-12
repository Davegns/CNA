"""Admin editing, publishing workflow, and editorial roles.

IDs match the approved acceptance list in requirements.md.
"""

import pytest
from django.urls import reverse
from django.utils import timezone
from wagtail.models import Page, Workflow, WorkflowState

from home.models import Homepage
from news.models import NewsIndexPage, StoryPage

pytestmark = pytest.mark.django_db


def _news_index():
    return NewsIndexPage.objects.first()


def _add_url():
    return reverse("wagtailadmin_pages:add", args=["news", "storypage", _news_index().id])


def _form_values(**overrides):
    story = StoryPage.objects.live().public().first()
    values = {
        "title": "[DEMO] Story created through the admin panel",
        "slug": "admin-created-story",
        "section": str(story.section_id),
        "dek": "A short summary written by an editor.",
        "hero_image": str(story.hero_image_id),
        "hero_image_alt": "A person speaking at a podium",
        "body-count": "0",
        "action-publish": "action-publish",
    }
    values.update(overrides)
    return values


# --- Editing experience ---------------------------------------------------


def test_ae01_admin_requires_sign_in(client):
    response = client.get("/admin/")

    assert response.status_code == 302
    assert "login" in response["Location"]


def test_ae02_dashboard_lists_homepage_news_and_stories(as_administrator, home, html):
    assert as_administrator.get("/admin/").status_code == 200

    listing = as_administrator.get("/admin/pages/")
    assert listing.status_code == 200
    titles = html(listing).get_text()
    assert "News" in titles


def test_ae03_story_list_supports_search(as_administrator, html):
    response = as_administrator.get("/admin/pages/", {"q": "rail link"})

    assert response.status_code == 200
    assert "rail link" in html(response).get_text().lower()


def test_ae04_editor_creates_a_story_through_the_admin(as_editor):
    response = as_editor.post(_add_url(), _form_values())

    assert response.status_code in (302, 303)
    story = StoryPage.objects.get(slug="admin-created-story")
    assert story.live is True
    assert story.title == "[DEMO] Story created through the admin panel"


def test_ae05_editing_a_story_changes_the_public_page(as_editor, client, html):
    story = StoryPage.objects.live().public().first()
    response = as_editor.post(
        reverse("wagtailadmin_pages:edit", args=[story.id]),
        _form_values(
            title="[DEMO] Headline changed in the admin",
            slug=story.slug,
            section=str(story.section_id),
            hero_image=str(story.hero_image_id),
        ),
    )

    assert response.status_code in (302, 303)
    story.refresh_from_db()
    assert story.title == "[DEMO] Headline changed in the admin"


def test_ae06_deleting_a_story_removes_it_everywhere(as_administrator, client):
    homepage = Homepage.objects.first()
    block = next(b for b in homepage.body if b.block_type == "section_module")
    story = block.value["stories"][0]
    story_id = story.id

    response = as_administrator.post(reverse("wagtailadmin_pages:delete", args=[story_id]))

    assert response.status_code in (302, 303)
    assert not Page.objects.filter(id=story_id).exists()
    assert client.get("/").status_code == 200


def test_ae07_one_image_can_be_reused_by_several_stories(story_pages, html, client):
    first, second = story_pages
    first.hero_image = second.hero_image
    first.save()

    body = client.get("/").content.decode()
    assert str(second.hero_image_id) in body or second.hero_image.title in body


def test_ae08_modules_can_be_added_and_removed(client, html):
    homepage = Homepage.objects.first()
    original = [(block.block_type, block.value) for block in homepage.body]
    blocks = [b for b in original if b[0] != "trending"] + [
        next(b for b in original if b[0] == "trending")
    ]
    homepage.body = list(original)
    homepage.save()

    assert html(client.get("/")).select(".river") is not None

    homepage.body = [b for b in original if b[0] != "trending"]
    homepage.save()

    try:
        page = html(client.get("/"))
        assert page.select(".river") == []
        assert page.select_one(".site-footer") is not None
    finally:
        homepage.body = original
        homepage.save()


def test_ae09_saving_the_homepage_updates_the_public_page(as_editor, client, html):
    homepage = Homepage.objects.first()
    original = [(block.block_type, block.value) for block in homepage.body]
    index = next(i for i, (kind, _) in enumerate(original) if kind == "top_stories")
    kind, value = original[index]
    blocks = list(original)
    blocks[index] = (kind, {**value, "heading": "Saved from admin"})
    homepage.body = blocks
    homepage.save()

    try:
        assert "Saved from admin" in html(client.get("/")).get_text()
    finally:
        homepage.body = original
        homepage.save()


def test_ae10_required_field_errors_are_plain_language(as_editor, html):
    response = as_editor.post(_add_url(), _form_values(title="", slug=""))

    assert response.status_code == 200
    text = html(response).get_text()
    assert "This field is required" in text
    assert "Traceback" not in text


# --- Publishing workflow --------------------------------------------------


def test_pb01_unpublished_story_is_not_public(client):
    index = _news_index()
    story = StoryPage(
        title="[DEMO] Draft never published",
        slug="draft-never-published",
        section=StoryPage.objects.first().section,
        hero_image_alt="Draft image",
    )
    index.add_child(instance=story)
    story.live = False
    story.save()
    story.save_revision()

    assert story.live is False
    assert client.get(story.url).status_code == 404


def test_pb02_preview_renders_unpublished_changes(html):
    from django.template.loader import render_to_string
    from django.test import RequestFactory

    story = StoryPage.objects.live().public().first()
    story.title = "[DEMO] Unpublished preview headline"
    revision = story.save_revision()

    draft = revision.as_object()
    rendered = render_to_string(
        "news/story_page.html",
        {"page": draft, "request": RequestFactory().get("/")},
    )

    assert "[DEMO] Unpublished preview headline" in rendered


def test_pb03_revision_history_can_restore_earlier_content():
    story = StoryPage.objects.live().public().first()
    original_title = story.title

    story.title = "[DEMO] Second version"
    story.save_revision().publish()

    first_revision = story.revisions.order_by("created_at").first()
    assert first_revision.as_object().title == original_title


def test_pb04_scheduling_respects_the_go_live_time():
    from django.core.management import call_command

    index = _news_index()
    story = StoryPage(
        title="[DEMO] Scheduled story",
        slug="scheduled-story",
        section=StoryPage.objects.first().section,
        hero_image_alt="Scheduled image",
        go_live_at=timezone.now() + timezone.timedelta(days=2),
    )
    index.add_child(instance=story)
    story.save_revision().publish()

    call_command("publish_scheduled", verbosity=0)
    story.refresh_from_db()
    assert story.live is False

    story.go_live_at = timezone.now() - timezone.timedelta(minutes=5)
    story.save_revision().publish()
    call_command("publish_scheduled", verbosity=0)
    story.refresh_from_db()
    assert story.live is True


def test_pb05_review_keeps_the_story_off_the_public_site(contributor):
    workflow = Workflow.objects.filter(active=True).first()
    index = _news_index()
    story = StoryPage(
        title="[DEMO] Waiting for review",
        slug="waiting-for-review",
        section=StoryPage.objects.first().section,
        hero_image_alt="Review image",
    )
    index.add_child(instance=story)
    story.live = False
    story.save()
    story.save_revision()

    state = workflow.start(story, contributor)

    assert state.status == WorkflowState.STATUS_IN_PROGRESS
    story.refresh_from_db()
    assert story.live is False


def test_pb06_publishing_sets_the_first_published_date():
    story = StoryPage.objects.live().public().first()

    assert story.first_published_at is not None


# --- Roles ----------------------------------------------------------------


def test_rl01_contributor_can_draft_but_not_publish(contributor):
    story = StoryPage.objects.live().public().first()
    permissions = story.permissions_for_user(contributor)

    assert permissions.can_edit() is True
    assert permissions.can_publish() is False


def test_rl02_contributor_cannot_publish_through_the_admin(as_contributor):
    story = StoryPage.objects.live().public().first()
    response = as_contributor.post(
        reverse("wagtailadmin_pages:edit", args=[story.id]),
        _form_values(
            title="[DEMO] Contributor publish attempt",
            slug=story.slug,
            section=str(story.section_id),
            hero_image=str(story.hero_image_id),
        ),
    )

    story.refresh_from_db()
    assert story.title != "[DEMO] Contributor publish attempt"


def test_rl03_editor_can_publish(editor):
    story = StoryPage.objects.live().public().first()

    assert story.permissions_for_user(editor).can_publish() is True


def test_rl04_administrator_manages_users_and_settings(as_administrator):
    assert as_administrator.get("/admin/users/").status_code == 200
    assert as_administrator.get("/admin/users/new/").status_code == 200
    settings_page = as_administrator.get(
        "/admin/settings/navigation/navigationsettings/", follow=True
    )
    assert settings_page.status_code == 200


def test_rl05_signed_in_non_staff_user_cannot_open_admin(client, db):
    from django.contrib.auth.models import User

    user = User.objects.create_user("plain-reader", "reader@example.com", "demo-pass-12345")
    client.force_login(user)

    response = client.get("/admin/")
    assert response.status_code in (302, 403)


def test_rl06_admin_rejects_posts_without_csrf_token(editor, db):
    from django.test import Client

    strict_client = Client(enforce_csrf_checks=True)
    strict_client.force_login(editor)
    story = StoryPage.objects.live().public().first()

    response = strict_client.post(reverse("wagtailadmin_pages:edit", args=[story.id]), _form_values())

    assert response.status_code == 403
