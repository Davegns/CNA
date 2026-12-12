"""Local development expectations."""

from pathlib import Path

import pytest
from django.conf import settings
from django.core.management import call_command

BASE_DIR = Path(__file__).resolve().parent.parent

pytestmark = pytest.mark.django_db


def test_dv01_tests_use_an_isolated_database():
    assert settings.DATABASES["default"]["NAME"] != BASE_DIR / "db.sqlite3"


def test_dv02_system_checks_pass():
    call_command("check", verbosity=0)


def test_dv03_seed_command_exists():
    from django.core.management import get_commands

    assert "seed_demo_content" in get_commands()


def test_dv04_homepage_admin_and_search_respond(client):
    assert client.get("/").status_code == 200
    assert client.get("/search/").status_code == 200
    assert client.get("/admin/").status_code == 302
