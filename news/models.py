from django.db import models
from modelcluster.fields import ParentalManyToManyField
from wagtail.admin.panels import FieldPanel, MultiFieldPanel, PublishingPanel
from wagtail.fields import RichTextField, StreamField
from wagtail.images import get_image_model_string
from wagtail.models import Page
from wagtail.search import index

from .blocks import StoryBodyBlock
from .publishing import publishing_blockers
from .references import remove_story_references


class Section(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=60, unique=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
        FieldPanel("display_order"),
    ]

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class Topic(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=60, unique=True)

    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
    ]

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Author(models.Model):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True)
    photo = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("role"),
        FieldPanel("photo"),
    ]

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class NewsIndexPage(Page):
    intro = RichTextField(blank=True)

    max_count = 1
    parent_page_types = ["home.Homepage"]
    subpage_types = ["news.StoryPage"]

    content_panels = Page.content_panels + [FieldPanel("intro")]

    template = "news/news_index_page.html"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["stories"] = (
            StoryPage.objects.live()
            .public()
            .descendant_of(self)
            .select_related("section", "hero_image")
            .order_by("-first_published_at")[:24]
        )
        return context


class StoryPage(Page):
    section = models.ForeignKey(
        Section,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="stories",
    )
    topics = ParentalManyToManyField(Topic, blank=True)
    authors = ParentalManyToManyField(Author, blank=True)
    dek = models.TextField(blank=True, help_text="Short summary shown on cards and under the headline.")
    hero_image = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    hero_caption = models.CharField(max_length=255, blank=True)
    hero_image_alt = models.CharField(
        max_length=255,
        blank=True,
        help_text="Describe the lead image for screen-reader users.",
    )
    is_sponsored = models.BooleanField(default=False)
    body = StreamField(StoryBodyBlock(), blank=True)

    parent_page_types = ["news.NewsIndexPage"]
    subpage_types = []

    search_fields = Page.search_fields + [
        index.SearchField("dek"),
        index.SearchField("body"),
        index.FilterField("section"),
        index.FilterField("is_sponsored"),
    ]

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("section"),
                FieldPanel("topics"),
                FieldPanel("authors"),
                FieldPanel("is_sponsored"),
            ],
            heading="Classification",
        ),
        FieldPanel("dek"),
        MultiFieldPanel(
            [
                FieldPanel("hero_image"),
                FieldPanel("hero_image_alt"),
                FieldPanel("hero_caption"),
            ],
            heading="Lead image",
        ),
        FieldPanel("body"),
    ]

    @property
    def display_date(self):
        return self.first_published_at

    @property
    def section_name(self):
        return self.section.name if self.section else "News"

    @property
    def hero_alt(self):
        return (self.hero_image_alt or "").strip() or self.title

    def publish_blockers(self):
        """Plain-language reasons this story cannot go live yet."""
        return publishing_blockers(self)

    def delete(self, *args, **kwargs):
        remove_story_references(self)
        return super().delete(*args, **kwargs)

    def get_json_ld(self):
        """Structured data for search engines."""
        data = {
            "@context": "https://schema.org",
            "@type": "NewsArticle",
            "headline": self.title,
            "url": self.full_url,
            "datePublished": self.first_published_at.isoformat() if self.first_published_at else None,
            "dateModified": self.last_published_at.isoformat() if self.last_published_at else None,
            "articleSection": self.section_name,
        }
        if self.dek:
            data["description"] = self.dek
        if self.hero_image_id:
            data["image"] = [self.hero_image.get_rendition("fill-1200x675").url]
        authors = [author.name for author in self.authors.all()]
        if authors:
            data["author"] = [{"@type": "Person", "name": name} for name in authors]
        return data

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["related_stories"] = (
            StoryPage.objects.live()
            .public()
            .exclude(pk=self.pk)
            .filter(section=self.section)
            .select_related("section", "hero_image")
            .order_by("-first_published_at")[:3]
        )
        return context
