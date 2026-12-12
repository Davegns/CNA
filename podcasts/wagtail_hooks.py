from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet

from .models import PodcastEpisode, PodcastShow


class PodcastShowViewSet(SnippetViewSet):
    model = PodcastShow
    icon = "microphone"
    menu_label = "Podcast shows"
    list_display = ("name", "slug", "display_order")
    search_fields = ("name",)
    ordering = ("display_order", "name")


class PodcastEpisodeViewSet(SnippetViewSet):
    model = PodcastEpisode
    icon = "media"
    menu_label = "Podcast episodes"
    list_display = ("title", "show", "duration_label", "published_at")
    list_filter = ("show",)
    search_fields = ("title", "show__name")


register_snippet(PodcastShowViewSet)
register_snippet(PodcastEpisodeViewSet)
