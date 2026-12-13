"""Drop rendition records whose files no longer exist.

Wagtail returns an existing rendition row without checking that its file is
still on disk, so a rendition whose file was lost (for example because the
media directory is ephemeral) would 404 forever. Removing the stale row lets
the next page render regenerate the file on demand.
"""

from django.core.management.base import BaseCommand
from wagtail.images import get_image_model


class Command(BaseCommand):
    help = (
        "Delete image renditions whose files are missing so they are regenerated "
        "on demand. Safe to run on every boot."
    )

    def handle(self, *args, **options):
        rendition_model = get_image_model().get_rendition_model()
        pruned = 0
        for rendition in rendition_model.objects.iterator():
            if not rendition.file.storage.exists(rendition.file.name):
                rendition.delete()
                pruned += 1
        self.stdout.write(f"Pruned {pruned} rendition record(s) with missing files.")
