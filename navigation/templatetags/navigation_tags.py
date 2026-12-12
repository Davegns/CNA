from django import template
from wagtail.models import Site

from navigation.models import NavigationSettings

register = template.Library()


@register.simple_tag(takes_context=True)
def navigation_settings(context):
    request = context.get("request")
    site = Site.find_for_request(request) if request else None
    if site is None:
        site = Site.objects.filter(is_default_site=True).first()
    if site is None:
        return NavigationSettings()
    return NavigationSettings.for_site(site)
