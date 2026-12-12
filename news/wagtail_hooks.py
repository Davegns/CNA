"""Editor-facing hooks: publish validation with plain-language messages."""

from django.contrib import messages
from django.shortcuts import redirect
from wagtail import hooks

from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet

from .models import Author, Section, Topic


class SectionViewSet(SnippetViewSet):
    model = Section
    icon = "folder-open-inverse"
    menu_label = "Sections"
    list_display = ("name", "slug", "display_order")
    list_export = ("name", "slug", "display_order")
    search_fields = ("name",)
    ordering = ("display_order", "name")


class TopicViewSet(SnippetViewSet):
    model = Topic
    icon = "tag"
    menu_label = "Topics"
    list_display = ("name", "slug")
    search_fields = ("name",)


class AuthorViewSet(SnippetViewSet):
    model = Author
    icon = "user"
    menu_label = "Authors"
    list_display = ("name", "role")
    search_fields = ("name",)


register_snippet(SectionViewSet)
register_snippet(TopicViewSet)
register_snippet(AuthorViewSet)


@hooks.register("before_publish_page")
def block_incomplete_story_publishing(request, page):
    blockers = getattr(page.specific, "publish_blockers", None)
    if blockers is None:
        return None

    problems = blockers()
    if not problems:
        return None

    for problem in problems:
        messages.error(request, problem)
    messages.error(request, "This story was saved as a draft and has not been published.")
    return redirect(request.path)
