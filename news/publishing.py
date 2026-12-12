"""Rules that decide whether a story may go live.

Keeping the rules in one place means the admin hook, the tests, and any future
API all agree on what "ready to publish" means.
"""

REQUIRED_MESSAGES = {
    "section": "Choose a section for this story.",
    "slug": "Add a slug so the story can have its own web address.",
    "hero_image": "Add a lead image.",
    "hero_image_alt": "Describe the lead image so screen-reader users know what it shows.",
}


def publishing_blockers(page):
    """Return plain-language reasons the story cannot be published."""
    problems = []

    if not page.section_id:
        problems.append(REQUIRED_MESSAGES["section"])
    if not (page.slug or "").strip():
        problems.append(REQUIRED_MESSAGES["slug"])
    if not page.hero_image_id:
        problems.append(REQUIRED_MESSAGES["hero_image"])
    elif not (page.hero_image_alt or "").strip():
        problems.append(REQUIRED_MESSAGES["hero_image_alt"])

    return problems
