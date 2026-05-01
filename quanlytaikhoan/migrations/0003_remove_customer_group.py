from django.db import migrations


CUSTOMER_GROUP_NAMES = [
    "Khách hàng",
    "Nhân viên Bán hàng",
]


def remove_customer_groups(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    User = apps.get_model("auth", "User")

    affected_user_ids = set()

    for group_name in CUSTOMER_GROUP_NAMES:
        for group in Group.objects.filter(name=group_name):
            affected_user_ids.update(group.user_set.values_list("id", flat=True))
            group.delete()

    for user in User.objects.filter(id__in=affected_user_ids):
        if user.is_superuser or user.groups.exists():
            continue
        user.is_active = False
        user.save(update_fields=["is_active"])


class Migration(migrations.Migration):
    dependencies = [
        ("quanlytaikhoan", "0002_cleanup_legacy_group_names"),
    ]

    operations = [
        migrations.RunPython(remove_customer_groups, migrations.RunPython.noop),
    ]
