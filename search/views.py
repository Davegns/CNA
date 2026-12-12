from django.core.paginator import Paginator
from django.shortcuts import render

from news.models import StoryPage, Topic


def search(request):
    query = request.GET.get("q", "").strip()
    topic_slug = request.GET.get("topic", "").strip()
    topic = Topic.objects.filter(slug=topic_slug).first() if topic_slug else None

    stories = StoryPage.objects.live().public().select_related("section", "hero_image")

    if topic:
        stories = stories.filter(topics=topic)

    if query:
        stories = stories.search(query)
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
