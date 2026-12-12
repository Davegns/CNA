from django.db import models
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import FieldPanel, InlinePanel, MultiFieldPanel
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.fields import StreamField
from wagtail.models import Orderable, Page

from .blocks import FooterLinksBlock


class NavItem(Orderable):
    MENU_CHOICES = [
        ("primary", "Primary"),
        ("secondary", "Secondary"),
    ]

    settings = ParentalKey(
        "navigation.NavigationSettings",
        related_name="nav_items",
        on_delete=models.CASCADE,
    )
    menu = models.CharField(max_length=20, choices=MENU_CHOICES, default="primary")
    label = models.CharField(max_length=60)
    page = models.ForeignKey(
        Page,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    url = models.CharField(max_length=255, blank=True, help_text="Used when no page is selected.")

    panels = [
        FieldPanel("menu"),
        FieldPanel("label"),
        FieldPanel("page"),
        FieldPanel("url"),
    ]

    @property
    def href(self):
        if self.page_id:
            return self.page.url
        return self.url or "#"

    @property
    def is_external(self):
        return self.href.startswith("http")


class FooterColumn(Orderable, ClusterableModel):
    settings = ParentalKey(
        "navigation.NavigationSettings",
        related_name="footer_columns",
        on_delete=models.CASCADE,
    )
    title = models.CharField(max_length=60)
    links = StreamField(FooterLinksBlock(), blank=True)

    panels = [
        FieldPanel("title"),
        FieldPanel("links"),
    ]


@register_setting(icon="site")
class NavigationSettings(BaseSiteSetting, ClusterableModel):
    brand_name = models.CharField(max_length=30, default="CNA")
    brand_tagline = models.CharField(max_length=80, blank=True)
    search_placeholder = models.CharField(max_length=80, default="Search")
    sign_in_label = models.CharField(max_length=40, default="Sign In")
    legal_text = models.CharField(max_length=255, blank=True, default="© 2026 CNA Clone. Educational project.")

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("brand_name"),
                FieldPanel("brand_tagline"),
                FieldPanel("search_placeholder"),
                FieldPanel("sign_in_label"),
            ],
            heading="Header",
        ),
        InlinePanel("nav_items", heading="Navigation items", label="Item"),
        InlinePanel("footer_columns", heading="Footer columns", label="Column"),
        FieldPanel("legal_text"),
    ]

    class Meta:
        verbose_name = "Navigation and footer"

    @property
    def primary_items(self):
        return [item for item in self.nav_items.all() if item.menu == "primary"]

    @property
    def secondary_items(self):
        return [item for item in self.nav_items.all() if item.menu == "secondary"]
