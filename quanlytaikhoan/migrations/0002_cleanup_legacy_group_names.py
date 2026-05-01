from django.db import migrations


ROLE_DELIVERY = "Nhân viên giao hàng"


def cleanup_legacy_group_names(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    target_group, _ = Group.objects.get_or_create(name=ROLE_DELIVERY)

    for legacy_name in ["Nhan viên Giao hàng", "Nhan vien Giao hàng", "Nhan vien Giao hang"]:
        for legacy_group in Group.objects.filter(name=legacy_name):
            if legacy_group.id == target_group.id:
                continue
            target_group.user_set.add(*legacy_group.user_set.values_list("id", flat=True))
            target_group.permissions.add(*legacy_group.permissions.values_list("id", flat=True))
            legacy_group.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("quanlytaikhoan", "0001_sync_ucd_groups"),
    ]

    operations = [
        migrations.RunPython(cleanup_legacy_group_names, migrations.RunPython.noop),
    ]
