from django.db import models
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.images import get_image_model_string

from news.models import Section


class PodcastShow(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    cover = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    external_url = models.URLField(blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
        FieldPanel("description"),
        FieldPanel("cover"),
        FieldPanel("external_url"),
        FieldPanel("display_order"),
    ]

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class PodcastEpisode(models.Model):
    show = models.ForeignKey(PodcastShow, on_delete=models.CASCADE, related_name="episodes")
    title = models.CharField(max_length=200)
    section = models.ForeignKey(
        Section,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    cover = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    duration_label = models.CharField(max_length=20, blank=True, help_text="For example: 24 min")
    published_at = models.DateField(null=True, blank=True)
    external_url = models.URLField(blank=True)

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("show"),
                FieldPanel("title"),
                FieldPanel("section"),
            ],
            heading="Episode",
        ),
        MultiFieldPanel(
            [
                FieldPanel("cover"),
                FieldPanel("duration_label"),
                FieldPanel("published_at"),
                FieldPanel("external_url"),
            ],
            heading="Display",
        ),
    ]

    class Meta:
        ordering = ["show__display_order", "-published_at", "title"]

    def __str__(self):
        return f"{self.show.name}: {self.title}"

    @property
    def display_cover(self):
        return self.cover or self.show.cover

    @property
    def link(self):
        return self.external_url or self.show.external_url or "#"
