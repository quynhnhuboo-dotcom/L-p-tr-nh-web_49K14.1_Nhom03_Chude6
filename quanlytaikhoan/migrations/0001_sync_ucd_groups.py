# Generated manually to align role groups with the UCD.

from django.db import migrations


ROLE_OWNER = "Chủ cửa hàng"
ROLE_WAREHOUSE = "Nhân viên kho"
ROLE_DELIVERY = "Nhân viên giao hàng"
ROLE_CUSTOMER = "Khách hàng"


def sync_ucd_groups(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    User = apps.get_model("auth", "User")
    Permission = apps.get_model("auth", "Permission")

    role_groups = {}
    for role_name in [ROLE_OWNER, ROLE_WAREHOUSE, ROLE_DELIVERY, ROLE_CUSTOMER]:
        role_groups[role_name], _ = Group.objects.get_or_create(name=role_name)

    legacy_map = {
        "Quản trị viên": ROLE_OWNER,
        "Nhân viên Kho": ROLE_WAREHOUSE,
        "Nhan vien Giao hàng": ROLE_DELIVERY,
        "Nhân viên Giao hàng": ROLE_DELIVERY,
        "Nhân viên Bán hàng": ROLE_CUSTOMER,
    }

    for legacy_name, new_name in legacy_map.items():
        for legacy_group in Group.objects.filter(name=legacy_name):
            target_group = role_groups[new_name]
            if legacy_group.id == target_group.id:
                continue

            target_group.user_set.add(*legacy_group.user_set.values_list("id", flat=True))
            target_group.permissions.add(*legacy_group.permissions.values_list("id", flat=True))
            legacy_group.delete()

    role_groups[ROLE_OWNER].user_set.add(*User.objects.filter(is_superuser=True).values_list("id", flat=True))

    for group in role_groups.values():
        group.permissions.clear()

    def grant_all_perms(group_name, app_labels):
        perms = Permission.objects.filter(content_type__app_label__in=app_labels)
        role_groups[group_name].permissions.add(*perms)

    def grant_model_perms(group_name, app_label, model_names):
        perms = Permission.objects.filter(
            content_type__app_label=app_label,
            content_type__model__in=model_names,
        )
        role_groups[group_name].permissions.add(*perms)

    grant_model_perms(ROLE_OWNER, "auth", ["user", "group"])
    grant_model_perms(ROLE_OWNER, "quanlykiemke", ["auditrecord", "auditrecorditem"])
    grant_all_perms(ROLE_WAREHOUSE, ["quanlynhacungcap", "xuat_nhaphang"])


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
        ("quanlynhacungcap", "0003_remove_nhacungcap_nguoi_lien_he_and_more"),
        ("xuat_nhaphang", "0010_goodsissue_ma_don_hang_tham_chieu_and_more"),
        ("quanlykiemke", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(sync_ucd_groups, migrations.RunPython.noop),
    ]
