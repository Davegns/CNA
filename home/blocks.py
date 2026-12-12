from wagtail import blocks
from wagtail.snippets.blocks import SnippetChooserBlock

STORY = "news.StoryPage"


class HeroGridBlock(blocks.StructBlock):
    heading = blocks.CharBlock(required=False, default="Top stories")
    lead = blocks.PageChooserBlock(page_type=STORY, help_text="Large lead story.")
    secondary = blocks.ListBlock(
        blocks.PageChooserBlock(page_type=STORY),
        min_num=1,
        max_num=4,
        help_text="Up to four supporting stories.",
    )

    class Meta:
        icon = "pick"
        label = "Hero grid"
        template = "home/partials/hero_grid.html"


class ShortRailBlock(blocks.StructBlock):
    heading = blocks.CharBlock(required=False, default="Latest")

    stories = blocks.ListBlock(
        blocks.PageChooserBlock(page_type=STORY),
        min_num=1,
        max_num=8,
    )

    class Meta:
        icon = "list-ul"
        label = "Short rail"
        template = "home/partials/short_rail.html"


class TopStoriesBlock(blocks.StructBlock):
    heading = blocks.CharBlock(required=False, default="More Top Stories")

    stories = blocks.ListBlock(
        blocks.PageChooserBlock(page_type=STORY),
        min_num=1,
        max_num=10,
    )

    class Meta:
        icon = "list-ol"
        label = "More Top Stories"
        template = "home/partials/top_stories.html"


class PodcastRailBlock(blocks.StructBlock):
    heading = blocks.CharBlock(required=False, default="Podcasts")

    episodes = blocks.ListBlock(
        SnippetChooserBlock("podcasts.PodcastEpisode"),
        min_num=1,
        max_num=12,
    )

    class Meta:
        icon = "microphone"
        label = "Podcasts rail"
        template = "home/partials/podcasts.html"


class SectionModuleBlock(blocks.StructBlock):
    section = SnippetChooserBlock("news.Section")
    heading = blocks.CharBlock(required=False, help_text="Defaults to the section name.")
    lead = blocks.PageChooserBlock(page_type=STORY, required=False)
    stories = blocks.ListBlock(
        blocks.PageChooserBlock(page_type=STORY),
        min_num=1,
        max_num=4,
    )
    more_link = blocks.PageChooserBlock(required=False, help_text="Optional destination for the More link.")

    class Meta:
        icon = "folder-open-inverse"
        label = "Section module"
        template = "home/partials/section_module.html"


class DiscoverMoreBlock(blocks.StructBlock):
    heading = blocks.CharBlock(required=False, default="Discover more")

    topics = blocks.ListBlock(
        SnippetChooserBlock("news.Topic"),
        min_num=1,
        max_num=12,
    )

    class Meta:
        icon = "tag"
        label = "Discover-more strip"
        template = "home/partials/discover_more.html"


class TrendingRiverBlock(blocks.StructBlock):
    heading = blocks.CharBlock(required=False, default="Trending")

    stories = blocks.ListBlock(
        blocks.PageChooserBlock(page_type=STORY),
        min_num=1,
        max_num=10,
    )

    class Meta:
        icon = "arrow-up"
        label = "Trending river"
        template = "home/partials/trending.html"


class HomepageBlocks(blocks.StreamBlock):
    hero_grid = HeroGridBlock()
    short_rail = ShortRailBlock()
    top_stories = TopStoriesBlock()
    podcasts = PodcastRailBlock()
    section_module = SectionModuleBlock()
    discover_more = DiscoverMoreBlock()
    trending = TrendingRiverBlock()

    class Meta:
        icon = "grip"
