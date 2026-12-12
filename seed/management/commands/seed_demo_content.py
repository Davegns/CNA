import io
import random
from datetime import timedelta

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image as PILImage
from PIL import ImageDraw, ImageFilter

from home.models import Homepage
from navigation.models import FooterColumn, NavItem, NavigationSettings
from news.models import Author, NewsIndexPage, Section, StoryPage, Topic
from podcasts.models import PodcastEpisode, PodcastShow
from wagtail.images import get_image_model
from wagtail.models import Page, Site

WagtailImage = get_image_model()

SECTIONS = [
    ("Singapore", "singapore", "#8c1d2f", "#e0556d"),
    ("Asia", "asia", "#123a63", "#3d7fb5"),
    ("World", "world", "#3b2f63", "#7a67b0"),
    ("Business", "business", "#0f4d3a", "#2f916f"),
    ("Sport", "sport", "#7a3b00", "#d98124"),
    ("Lifestyle", "lifestyle", "#6b2752", "#b5538c"),
]

SECTION_COLORS = {slug: (start, end) for _, slug, start, end in SECTIONS}
SECTION_SLUGS = {name: slug for name, slug, _, _ in SECTIONS}

TOPICS = [
    "Singapore",
    "Asia",
    "World",
    "Business",
    "Sport",
    "Lifestyle",
    "Entertainment",
    "Technology",
    "Health",
    "Travel",
    "K-pop",
    "Celebrity",
    "Environment",
    "Politics",
    "Economy",
    "Football",
]

AUTHORS = [
    ("[DEMO] Wei Ling Tan", "Senior Correspondent"),
    ("[DEMO] Arjun Menon", "Asia Correspondent"),
    ("[DEMO] Sarah Lim", "Business Reporter"),
    ("[DEMO] Daniel Ong", "Sports Editor"),
    ("[DEMO] Priya Nair", "Lifestyle Writer"),
    ("[DEMO] Marcus Chua", "Commentary Editor"),
]

HEADLINES = {
    "Singapore": [
        "New rail link aims to cut travel time across the east by 20 minutes",
        "HDB launches fresh grants for first-time buyers in mature estates",
        "Community gardens double in number as residents take up urban farming",
        "Singapore rolls out digital identity upgrade for public services",
        "Schools pilot later start times to improve student wellbeing",
        "Coastal clean-up draws record 8,000 volunteers this weekend",
        "New hawker centre opens with 40 stalls and night dining",
    ],
    "Asia": [
        "Southeast Asian leaders agree on cross-border energy framework",
        "Typhoon response tests regional emergency supply chains",
        "Regional trade pact expands to cover digital services",
        "Youth job schemes gain traction across three economies",
        "River restoration project reopens historic transport routes",
        "Cross-border rail service adds daily departures",
        "Monsoon insurance scheme covers small farmers for first time",
    ],
    "World": [
        "Global climate summit ends with new funding pledge for adaptation",
        "Central banks signal slower pace of rate cuts next year",
        "Aid agencies scale up relief as drought spreads across region",
        "Historic city centre reopens after five-year restoration",
        "New shipping rules target emissions from older vessels",
        "Space programme confirms first crewed lunar flyby date",
        "Vaccination drive reaches remote communities by boat",
    ],
    "Business": [
        "Local firms report stronger earnings as export demand recovers",
        "Retail landlords rethink mall layouts for hybrid work habits",
        "Chipmakers expand capacity in the region despite cost pressure",
        "Green bond issuance triples in the first half of the year",
        "Small businesses turn to automation to fill labour gaps",
        "Logistics operators trial electric fleets on key routes",
    ],
    "Sport": [
        "National swimmer breaks 200m record at regional meet",
        "Football league confirms expansion to 14 clubs",
        "Badminton pair reaches final after three-set thriller",
        "Marathon route changed to reduce congestion in the city",
        "Youth academy signs first overseas development partnership",
        "Netball squad names new captain ahead of Asian series",
    ],
    "Lifestyle": [
        "Neighbourhood cafes reinvent the weekend brunch",
        "Designers revive traditional textiles for modern wardrobes",
        "Long-distance walking routes gain popularity among locals",
        "Home cooks share recipes built around market produce",
        "Wellness retreats shift focus from detox to sleep",
        "Independent bookshops build communities around readings",
        "Street photography project documents changing heartlands",
    ],
}

PARAGRAPHS = [
    "The announcement was made during a briefing on Friday, with officials describing the plan as a practical step rather than a broad policy shift.",
    "Analysts said the change reflects growing demand from residents and businesses, though several details still need to be worked out over the coming months.",
    "People affected by the change will be able to provide feedback through public sessions scheduled for early next year.",
    "Authorities added that progress will be reviewed every quarter, with results published so that the public can track what has changed.",
    "Community groups welcomed the move but called for clearer timelines and more support for smaller operators.",
]

PODCAST_SHOWS = [
    ("[DEMO] The Daily Brief", "daily-brief", "#a11227", "#e2566b"),
    ("[DEMO] Asia Explained", "asia-explained", "#123a63", "#4f8fc4"),
    ("[DEMO] Money Talks", "money-talks", "#0f4d3a", "#39a37c"),
    ("[DEMO] Work It", "work-it", "#4a2f63", "#8a68ad"),
    ("[DEMO] Deep Dive", "deep-dive", "#7a3b00", "#dd8d31"),
    ("[DEMO] The Big Read", "the-big-read", "#5c1d4a", "#b0558f"),
]

EPISODE_TITLES = [
    "What the new rail plan means for commuters",
    "Inside a city learning to live with extreme heat",
    "Why small businesses are buying robots",
    "The quiet rise of the four-day work week",
    "Can tourism grow without overwhelming old towns",
    "How shipping lanes are being redrawn",
    "The economics of a neighbourhood bakery",
    "What young voters want from local government",
    "Why sleep clinics are booked out",
    "The return of the long weekend train trip",
    "How a market stall went regional",
    "The next chapter for the city's waterfront",
    "Why football clubs are investing in youth",
    "What happens after the factory closes",
    "The new rules for remote work",
    "How museums are redesigning for families",
    "The business of second-hand fashion",
    "What the census tells us about ageing",
]


def hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def build_image(title, label, size, start, end):
    """Draw abstract artwork.

    No wording is drawn into the pixels: renditions crop images to many shapes,
    so baked-in text would appear cut off in thumbnails. All wording lives in
    the card markup instead.
    """
    width, height = size
    img = PILImage.new("RGB", size)
    draw = ImageDraw.Draw(img)
    top = hex_to_rgb(start)
    bottom = hex_to_rgb(end)
    ink = hex_to_rgb(end)

    for y in range(height):
        ratio = y / max(height - 1, 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * ratio) for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)

    # Soft light source in the upper left.
    glow = PILImage.new("L", size, 0)
    glow_draw = ImageDraw.Draw(glow)
    glow_radius = int(width * 0.55)
    glow_draw.ellipse(
        [-glow_radius, -glow_radius, glow_radius, glow_radius],
        fill=70,
    )
    glow = glow.filter(ImageFilter.GaussianBlur(radius=max(8, width // 12)))
    img = PILImage.composite(PILImage.new("RGB", size, (255, 255, 255)), img, glow)

    draw = ImageDraw.Draw(img, "RGBA")

    # Angular bands keep each section visually distinct without any wording.
    band = int(height * 0.16)
    for index in range(3):
        offset = int(height * (0.55 + index * 0.16))
        draw.polygon(
            [
                (0, offset),
                (width, offset - band),
                (width, offset - band // 2),
                (0, offset + band // 2),
            ],
            fill=(255, 255, 255, 26),
        )

    stroke = max(3, width // 220)
    radius = int(width * 0.3)
    draw.ellipse(
        [width - radius, height - radius, width + radius, height + radius],
        outline=(255, 255, 255, 90),
        width=stroke,
    )
    draw.ellipse(
        [width - int(radius * 0.55), height - int(radius * 0.55), width + int(radius * 0.55), height + int(radius * 0.55)],
        outline=(255, 255, 255, 55),
        width=stroke,
    )

    # Corner accent, safely inside every crop.
    inset = int(width * 0.06)
    draw.rectangle(
        [inset, inset, inset + int(width * 0.09), inset + stroke * 3],
        fill=ink + (200,),
    )

    return img


def save_wagtail_image(title, label, size, start, end, name):
    img = build_image(title, label, size, start, end)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=86)
    image = WagtailImage(
        title=f"[DEMO] {title[:120]}",
        description=f"Decorative gradient artwork for: {title}",
        file=ContentFile(buffer.getvalue(), name=name),
    )
    image.save()
    return image


class Command(BaseCommand):
    help = "Create demo homepage content for local testing."

    def add_arguments(self, parser):
        parser.add_argument(
            "--purge",
            action="store_true",
            help="Delete existing demo content before seeding.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(2026)

        if options["purge"]:
            self.purge()

        existing_home = Homepage.objects.filter(slug="home").first()
        if existing_home and not options["purge"]:
            self.stdout.write(
                self.style.WARNING("Demo homepage already exists. Use --purge to rebuild.")
            )
            return

        root = Page.get_first_root_node()
        welcome = Page.objects.filter(depth=2, slug="home").first()
        if welcome and welcome.title.startswith("Welcome to your new Wagtail site"):
            welcome.delete()

        sections = self.create_sections()
        topics = self.create_topics()
        authors = self.create_authors()

        homepage = self.create_homepage(root)
        news_index = self.create_news_index(homepage)

        stories = self.create_stories(news_index, sections, topics, authors)
        shows, episodes = self.create_podcasts(sections)

        self.build_homepage(homepage, stories, episodes, topics, sections)
        self.create_navigation(homepage)
        self.create_editorial_groups()
        self.attach_review_workflow(news_index)
        self.create_superuser()

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(stories)} stories and {len(episodes)} episodes."))
        self.stdout.write("Admin: http://127.0.0.1:8000/admin/ (admin / admin12345)")

    def purge(self):
        self.stdout.write("Removing previous demo content...")
        root = Page.get_first_root_node()
        site = Site.objects.filter(is_default_site=True).first()
        if site:
            site.root_page = root
            site.save()

        for page in Homepage.objects.all():
            page.delete()
        for page in NewsIndexPage.objects.all():
            page.delete()

        PodcastEpisode.objects.all().delete()
        PodcastShow.objects.all().delete()
        StoryPage.objects.all().delete()
        Topic.objects.all().delete()
        Section.objects.all().delete()
        Author.objects.all().delete()
        NavigationSettings.objects.all().delete()
        WagtailImage.objects.filter(title__startswith="[DEMO]").delete()

    def create_sections(self):
        sections = {}
        for index, (name, slug, _, _) in enumerate(SECTIONS):
            sections[slug] = Section.objects.create(name=name, slug=slug, display_order=index)
        return sections

    def create_topics(self):
        topics = {}
        for name in TOPICS:
            slug = name.lower().replace(" ", "-")
            topics[slug] = Topic.objects.create(name=name, slug=slug)
        return topics

    def create_authors(self):
        return [Author.objects.create(name=name, role=role) for name, role in AUTHORS]

    def create_homepage(self, root):
        homepage = Homepage(
            title="CNA Clone Home",
            slug="home",
            seo_title="CNA Clone - Breaking News and Analysis",
            search_description="A desktop homepage clone built with Django and Wagtail for educational use.",
        )
        root.add_child(instance=homepage)

        site, _ = Site.objects.get_or_create(
            hostname="localhost",
            defaults={"port": 80, "site_name": "CNA Clone", "root_page": homepage, "is_default_site": True},
        )
        site.root_page = homepage
        site.site_name = "CNA Clone"
        site.save()
        return homepage

    def create_news_index(self, homepage):
        index = NewsIndexPage(
            title="News",
            slug="news",
            intro="<p>All demo stories published in this clone.</p>",
        )
        homepage.add_child(instance=index)
        index.save_revision().publish()
        return index

    def create_stories(self, news_index, sections, topics, authors):
        stories = []
        now = timezone.now()
        offset = 0

        for section_name, titles in HEADLINES.items():
            section_slug = SECTION_SLUGS[section_name]
            section = sections[section_slug]
            section_topics = [topics[section_slug]] if section_slug in topics else []
            extra_topic = topics[random.choice([k for k in topics if k not in sections])]

            for title in titles:
                start, end = SECTION_COLORS[section_slug]
                hero = save_wagtail_image(
                    title,
                    section.name,
                    (1200, 675),
                    start,
                    end,
                    f"demo-{section_slug}-{offset}.jpg",
                )

                body = [{"type": "paragraph", "value": f"<p>{PARAGRAPHS[0]}</p>"}]
                if offset % 3 == 0:
                    body.append({"type": "heading", "value": "What happens next"})
                body.append({"type": "paragraph", "value": f"<p>{PARAGRAPHS[1]}</p>"})
                if offset % 4 == 0:
                    body.append(
                        {
                            "type": "quote",
                            "value": {
                                "quote": "The details will matter more than the announcement.",
                                "attribution": "Demo analyst",
                            },
                        }
                    )
                body.append({"type": "paragraph", "value": f"<p>{PARAGRAPHS[2]}</p>"})

                story = StoryPage(
                    title=f"[DEMO] {title}",
                    slug=f"demo-{section_slug}-{offset}",
                    section=section,
                    dek=PARAGRAPHS[3],
                    hero_image=hero,
                    hero_image_alt=f"{section.name} illustration for the demo story: {title}",
                    hero_caption="Demo image generated for local testing.",
                    body=body,
                    first_published_at=now - timedelta(hours=offset * 3 + 1),
                )
                news_index.add_child(instance=story)

                story.topics.add(*[t for t in section_topics if t])
                story.topics.add(extra_topic)
                story.authors.add(authors[offset % len(authors)])

                story.save_revision().publish()

                stories.append(story)
                offset += 1

        return stories

    def create_podcasts(self, sections):
        shows = []
        episodes = []
        section_names = list(sections.values())
        now = timezone.now().date()

        for index, (name, slug, start, end) in enumerate(PODCAST_SHOWS):
            cover = save_wagtail_image(name, "Podcast", (600, 600), start, end, f"demo-show-{slug}.jpg")
            show = PodcastShow.objects.create(
                name=name,
                slug=slug,
                description="Demo podcast programme for local testing.",
                cover=cover,
                external_url="#",
                display_order=index,
            )
            shows.append(show)

        for index, title in enumerate(EPISODE_TITLES):
            show = shows[index % len(shows)]
            episode = PodcastEpisode.objects.create(
                show=show,
                title=f"[DEMO] {title}",
                section=section_names[index % len(section_names)],
                duration_label=f"{18 + index % 24} min",
                published_at=now - timedelta(days=index),
                external_url="#",
            )
            episodes.append(episode)

        return shows, episodes

    def build_homepage(self, homepage, stories, episodes, topics, sections):
        by_section = {}
        for story in stories:
            by_section.setdefault(story.section.slug, []).append(story)

        lead = stories[0]

        homepage.body = [
            (
                "hero_grid",
                {
                    "heading": "Top stories",
                    "lead": lead,
                    "secondary": stories[1:5],
                },
            ),
            (
                "short_rail",
                {
                    "heading": "Latest",
                    "stories": stories[5:13],
                },
            ),
            (
                "top_stories",
                {
                    "heading": "More Top Stories",
                    "stories": stories[13:23],
                },
            ),
            (
                "podcasts",
                {
                    "heading": "Podcasts",
                    "episodes": episodes[:5],
                },
            ),
        ]

        for slug in ("singapore", "asia", "world", "business", "sport", "lifestyle"):
            section = sections[slug]
            section_stories = by_section.get(slug, [])
            if len(section_stories) < 5:
                continue
            homepage.body.append(
                (
                    "section_module",
                    {
                        "section": section,
                        "heading": section.name,
                        "lead": section_stories[0],
                        "stories": section_stories[1:5],
                        "more_link": None,
                    },
                )
            )

        chip_topics = [topics[key] for key in ("singapore", "asia", "world", "business", "sport", "lifestyle", "technology", "health", "travel", "k-pop", "celebrity", "environment")]

        homepage.body.append(
            (
                "discover_more",
                {
                    "heading": "Discover more",
                    "topics": chip_topics,
                },
            )
        )
        homepage.body.append(
            (
                "trending",
                {
                    "heading": "Trending",
                    "stories": stories[10:20],
                },
            )
        )

        homepage.save_revision().publish()

    def create_navigation(self, homepage):
        site = Site.objects.filter(is_default_site=True).first()
        settings = NavigationSettings.for_site(site)
        settings.brand_name = "CNA"
        settings.brand_tagline = "An educational clone of the CNA homepage, built with Django and Wagtail."
        settings.search_placeholder = "Search CNA"
        settings.sign_in_label = "Sign In"
        settings.legal_text = "© 2026 CNA Clone. Educational project, not affiliated with Mediacorp."
        settings.save()

        primary = [
            ("News", "/"),
            ("CNA Insider", "/search/?q=insider"),
            ("Lifestyle", "/search/?q=lifestyle"),
            ("Luxury", "/search/?q=luxury"),
            ("Watch", "/search/?q=watch"),
            ("Listen", "/search/?q=podcast"),
        ]
        secondary = [
            ("Singapore", "/search/?q=singapore"),
            ("Asia", "/search/?q=asia"),
            ("World", "/search/?q=world"),
            ("Business", "/search/?q=business"),
            ("Sport", "/search/?q=sport"),
            ("Commentary", "/search/?q=commentary"),
            ("CNA Explains", "/search/?q=explains"),
        ]

        for order, (label, url) in enumerate(primary):
            NavItem.objects.create(
                settings=settings, menu="primary", label=label, url=url, sort_order=order
            )
        for order, (label, url) in enumerate(secondary):
            NavItem.objects.create(
                settings=settings, menu="secondary", label=label, url=url, sort_order=order
            )

        columns = {
            "About CNA": [("About us", "/search/?q=about"), ("Contact", "/search/?q=contact"), ("Advertise", "/search/?q=advertise")],
            "Follow us": [("YouTube", "/search/?q=youtube"), ("Instagram", "/search/?q=instagram"), ("LinkedIn", "/search/?q=linkedin")],
            "Platforms": [("App Store", "/search/?q=app"), ("Google Play", "/search/?q=app"), ("WhatsApp", "/search/?q=whatsapp")],
            "Legal": [("Terms of use", "/search/?q=terms"), ("Privacy policy", "/search/?q=privacy"), ("Accessibility", "/search/?q=accessibility")],
        }

        for order, (title, links) in enumerate(columns.items()):
            column = FooterColumn(settings=settings, title=title, sort_order=order)
            column.links = [
                {"type": "link", "value": {"label": label, "url": url}} for label, url in links
            ]
            column.save()

    def create_editorial_groups(self):
        from news.permissions import setup_editorial_groups

        setup_editorial_groups()

    def attach_review_workflow(self, news_index):
        """Send new stories through editorial review before they go live."""
        from wagtail.models import Workflow, WorkflowPage

        workflow = Workflow.objects.filter(active=True).first()
        if workflow:
            WorkflowPage.objects.get_or_create(workflow=workflow, page=news_index)

    def create_superuser(self):
        from django.contrib.auth import get_user_model

        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin12345")
