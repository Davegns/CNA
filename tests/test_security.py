"""Security expectations for a public news site with a private admin."""

import re
from pathlib import Path

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from home.models import Homepage
from news.models import StoryPage

pytestmark = pytest.mark.django_db

BASE_DIR = Path(__file__).resolve().parent.parent


def test_sc01_secrets_are_not_committed():
    settings_source = (BASE_DIR / "cna_clone" / "settings.py").read_text()

    assert 'SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY"' in settings_source
    assert not re.search(r'SECRET_KEY\s*=\s*["\'](?!dev-only)', settings_source)

    for path in BASE_DIR.rglob("*.py"):
        if ".venv" in str(path) or "tests" in path.parts:
            continue
        content = path.read_text(errors="ignore")
        assert "-----BEGIN RSA PRIVATE KEY-----" not in content
        assert "AKIA" not in content


def test_sc02_no_public_endpoint_can_change_content(client):
    before = StoryPage.objects.count()
    homepage_before = Homepage.objects.first().last_published_at

    for path in ("/", "/search/", "/news/demo-singapore-0/"):
        response = client.post(path, {"title": "[DEMO] Hacked headline"})
        assert response.status_code in (200, 403, 405)

    assert StoryPage.objects.count() == before
    assert Homepage.objects.first().last_published_at == homepage_before


def test_sc03_uploads_are_restricted_by_type(as_editor, db):
    from django.urls import reverse

    bad_file = SimpleUploadedFile("payload.txt", b"not an image", content_type="text/plain")
    response = as_editor.post(reverse("wagtailimages:add"), {"title": "Bad upload", "file": bad_file})

    assert response.status_code == 200
    assert "Not a supported image format" in response.content.decode() or (
        "error" in response.content.decode().lower()
    )


def test_sc04_user_input_is_escaped():
    from django.test import Client

    response = Client().get("/search/", {"q": "<img src=x onerror=alert(1)>"})
    body = response.content.decode()

    assert "<img src=x onerror=alert(1)>" not in body
    assert "&lt;img" in body
