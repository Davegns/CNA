"""Remove references to a deleted story so the homepage keeps rendering."""

from home.models import Homepage

STORY_LIST_BLOCKS = ("short_rail", "top_stories", "trending")


def _without(pages, story):
    return [page for page in pages if page and page.pk != story.pk]


def remove_story_references(story):
    """Drop ``story`` from every homepage module that points at it."""
    changed = False

    for homepage in Homepage.objects.all():
        new_body = []

        for block in homepage.body:
            value = block.value
            block_type = block.block_type

            if block_type == "hero_grid":
                secondary = list(value.get("secondary", []))
                lead = value.get("lead")
                kept = _without(secondary, story)
                if len(kept) != len(secondary) or (lead and lead.pk == story.pk):
                    changed = True
                    new_body.append(
                        (
                            block_type,
                            {
                                "heading": value.get("heading", ""),
                                "lead": kept.pop(0) if (lead and lead.pk == story.pk and kept) else (None if lead and lead.pk == story.pk else lead),
                                "secondary": kept,
                            },
                        )
                    )
                    continue

            elif block_type in STORY_LIST_BLOCKS:
                stories = list(value.get("stories", []))
                kept = _without(stories, story)
                if len(kept) != len(stories):
                    changed = True
                    new_body.append((block_type, {"heading": value.get("heading", ""), "stories": kept}))
                    continue

            elif block_type == "section_module":
                stories = list(value.get("stories", []))
                lead = value.get("lead")
                kept = _without(stories, story)
                if len(kept) != len(stories) or (lead and lead.pk == story.pk):
                    changed = True
                    new_body.append(
                        (
                            block_type,
                            {
                                "section": value.get("section"),
                                "heading": value.get("heading", ""),
                                "lead": None if (lead and lead.pk == story.pk) else lead,
                                "stories": kept,
                                "more_link": value.get("more_link"),
                            },
                        )
                    )
                    continue

            new_body.append((block_type, value))

        if changed:
            homepage.body = new_body
            homepage.save()
            homepage.save_revision().publish()

    return changed
