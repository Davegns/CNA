"""Editorial roles, mapped onto Wagtail's page permissions."""

from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from wagtail.models import Collection, GroupCollectionPermission, GroupPagePermission, Page

CONTRIBUTOR = "Contributor"
EDITOR = "Editor"
ADMINISTRATOR = "Administrator"

# A contributor may write but never publish; an editor may publish.
PERMISSIONS = {
    CONTRIBUTOR: ("add", "edit"),
    EDITOR: ("add", "edit", "publish"),
    ADMINISTRATOR: ("add", "edit", "publish", "lock", "bulk_delete"),
}

# Wagtail stores page permission codenames on the Page content type.
PAGE_PERMISSION_CODENAMES = {
    "add": "add_page",
    "edit": "change_page",
    "publish": "publish_page",
    "lock": "lock_page",
    "bulk_delete": "bulk_delete_page",
}


def _page_permission(page, permission_type):
    content_type = ContentType.objects.get_for_model(page.specific_class or Page)
    return Permission.objects.get(
        content_type=content_type,
        codename=PAGE_PERMISSION_CODENAMES[permission_type],
    )


def _access_admin_permission():
    content_type = ContentType.objects.get(app_label="wagtailadmin", model="admin")
    permission, _ = Permission.objects.get_or_create(
        content_type=content_type,
        codename="access_admin",
        defaults={"name": "Can access the Wagtail admin"},
    )
    return permission


MEDIA_PERMISSIONS = {
    ("wagtailimages", "image"): ("add_image", "change_image"),
    ("wagtaildocs", "document"): ("add_document", "change_document"),
}


def _media_permissions(app_label, model, codenames):
    content_type = ContentType.objects.get(app_label=app_label, model=model)
    return list(Permission.objects.filter(content_type=content_type, codename__in=codenames))


def _grant_media_permissions(group):
    root_collection = Collection.get_first_root_node()
    for (app_label, model), codenames in MEDIA_PERMISSIONS.items():
        for permission in _media_permissions(app_label, model, codenames):
            GroupCollectionPermission.objects.get_or_create(
                collection=root_collection,
                group=group,
                permission=permission,
            )


def setup_editorial_groups(root_page=None):
    """Create the three editorial groups and grant page permissions."""
    root_page = root_page or Page.get_first_root_node()
    access = _access_admin_permission()
    groups = {}

    for name, permission_types in PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=name)
        group.permissions.add(access)

        for permission_type in permission_types:
            GroupPagePermission.objects.get_or_create(
                group=group,
                page=root_page,
                permission=_page_permission(root_page, permission_type),
            )

        _grant_media_permissions(group)
        groups[name] = group

    return groups
