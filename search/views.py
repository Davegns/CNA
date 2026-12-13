import re

from django.core.paginator import Paginator
from django.db import DatabaseError
from django.db.models import Case, IntegerField, Q, When
from django.shortcuts import render

from news.models import StoryPage, Topic

SEARCHABLE_FIELDS = (
    "title",
    "dek",
    "section__name",
    "topics__name",
    "authors__name",
)


def _substring_matches(stories, query):
    """Case-insensitive matches so partial words and section names still work."""
    words = [word for word in re.findall(r"\w+", query) if len(word) >= 3] or [query]
    condition = Q()
    for word in words:
        match = Q()
        for field in SEARCHABLE_FIELDS:
            match |= Q(**{f"{field}__icontains": word})
        condition &= match
    return stories.filter(condition).distinct()


def _apply_query(stories, query):
    # Search the unconstrained page set and intersect by primary key: the
    # backend cannot translate extra ORM filters such as a topic join.
    allowed_ids = set(stories.values_list("pk", flat=True))
    try:
        ranked_ids = [
            story.pk for story in StoryPage.objects.search(query) if story.pk in allowed_ids
        ]
    except DatabaseError:
        # FTS syntax errors (for example an unmatched quote) must not 500 the page.
        ranked_ids = []
    seen = set(ranked_ids)
    extra_ids = [
        pk
        for pk in _substring_matches(stories, query)
        .order_by("-first_published_at")
        .values_list("pk", flat=True)
        if pk not in seen
    ]
    ids = ranked_ids + extra_ids
    if not ids:
        return stories.none()

    ranking = Case(
        *[When(pk=pk, then=position) for position, pk in enumerate(ids)],
        output_field=IntegerField(),
    )
    return stories.filter(pk__in=ids).order_by(ranking)


def search(request):
    query = request.GET.get("q", "").strip()
    topic_slug = request.GET.get("topic", "").strip()
    topic = Topic.objects.filter(slug=topic_slug).first() if topic_slug else None

    stories = StoryPage.objects.live().public().select_related("section", "hero_image")

    if topic:
        stories = stories.filter(topics=topic)

    if query:
        stories = _apply_query(stories, query)
    else:
        stories = stories.order_by("-first_published_at")

    paginator = Paginator(stories, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "query": query,
        "topic": topic,
        "page_obj": page_obj,
        "result_count": paginator.count,
    }
    return render(request, "search/search.html", context)
