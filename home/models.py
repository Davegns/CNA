from functools import cached_property

from wagtail.admin.panels import FieldPanel
from wagtail.fields import StreamField
from wagtail.models import Page

from .blocks import HomepageBlocks


class Homepage(Page):
    max_count = 1
    subpage_types = ["news.NewsIndexPage"]
    parent_page_types = ["wagtailcore.Page"]

    body = StreamField(HomepageBlocks(), blank=True, verbose_name="Homepage modules")

    content_panels = Page.content_panels + [
        FieldPanel("body"),
    ]

    template = "home/homepage.html"

    @cached_property
    def layout(self):
        blocks = list(self.body)
        hero = next((block for block in blocks if block.block_type == "hero_grid"), None)
        rail = next((block for block in blocks if block.block_type == "short_rail"), None)
        banded = {id(hero), id(rail)} if hero else set()

        rows = []
        if hero:
            rows.append({"type": "band", "hero": hero, "rail": rail})

        for block in blocks:
            if id(block) in banded:
                continue
            rows.append({"type": "module", "block": block})
        return rows

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["nav_page"] = self
        return context
