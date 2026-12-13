"""Shared test fixtures.

The demo site is created once per session: generating 40 seeded stories with
images is the slowest part of the suite, and every test reads from the same
committed data.
"""

import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from django.contrib.auth.models import Group, User
from django.core.management import call_command

PASSWORD = "demo-pass-12345"
BASE_DIR = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session", autouse=True)
def demo_site(django_db_setup, django_db_blocker):
    with django_db_blocker.unblock():
        call_command("seed_demo_content", purge=True, verbosity=0)


@pytest.fixture
def html():
    """Parse a Django test-client response into a queryable document."""

    def parse(response):
        return BeautifulSoup(response.content, "html.parser")

    return parse


@pytest.fixture
def home(client):
    return client.get("/")


def _make_user(group_name, username, superuser=False):
    if superuser:
        return User.objects.create_superuser(username, f"{username}@example.com", PASSWORD)

    user = User.objects.create_user(username, f"{username}@example.com", PASSWORD)
    user.groups.add(Group.objects.get(name=group_name))
    return user


@pytest.fixture
def story_pages(db):
    from news.models import StoryPage

    return list(StoryPage.objects.live().public()[:2])


@pytest.fixture
def contributor(db):
    return _make_user("Contributor", "test-contributor")


@pytest.fixture
def editor(db):
    return _make_user("Editor", "test-editor")


@pytest.fixture
def administrator(db):
    return _make_user(None, "test-admin", superuser=True)


@pytest.fixture
def as_contributor(client, contributor):
    client.force_login(contributor)
    return client


@pytest.fixture
def as_editor(client, editor):
    client.force_login(editor)
    return client


@pytest.fixture
def as_administrator(client, administrator):
    client.force_login(administrator)
    return client


def _free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_for_server(url, timeout=45):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return True
        except (urllib.error.URLError, OSError):
            time.sleep(0.3)
    return False


@pytest.fixture(scope="session")
def demo_server(tmp_path_factory):
    """A real server with its own database, for browser tests.

    pytest-django flushes the database after every transactional test, which
    would wipe the demo site mid-run. This server keeps its own copy.
    """
    workdir = tmp_path_factory.mktemp("demo-server")
    env = {
        **os.environ,
        "DJANGO_DB_PATH": str(workdir / "demo.sqlite3"),
        "DJANGO_MEDIA_ROOT": str(workdir / "media"),
        "DJANGO_DEBUG": "1",
        "DJANGO_ALLOW_ASYNC_UNSAFE": "1",
    }

    subprocess.run(
        [sys.executable, "manage.py", "migrate", "--noinput"],
        cwd=BASE_DIR, env=env, check=True, capture_output=True,
    )
    subprocess.run(
        [sys.executable, "manage.py", "seed_demo_content"],
        cwd=BASE_DIR, env=env, check=True, capture_output=True,
    )

    port = _free_port()
    process = subprocess.Popen(
        [sys.executable, "manage.py", "runserver", f"127.0.0.1:{port}", "--noreload"],
        cwd=BASE_DIR, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"

    try:
        if not _wait_for_server(url):
            process.terminate()
            pytest.skip("Demo server did not start")
        yield url
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:  # pragma: no cover
            process.kill()


@pytest.fixture
def browser():
    """A Chromium instance for browser tests, skipped when unavailable."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:  # pragma: no cover - Playwright is optional locally
        pytest.skip("Playwright is not installed")

    with sync_playwright() as playwright:
        try:
            instance = playwright.chromium.launch()
        except Exception as error:  # pragma: no cover - browser not downloaded
            pytest.skip(f"Chromium is not available: {error}")
        yield instance
        instance.close()
