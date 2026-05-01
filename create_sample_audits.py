import os
from datetime import timedelta

import django
from django.utils import timezone

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ltw_3.settings")
django.setup()

from django.contrib.auth.models import User

from quanlykiemke.models import AuditRecord, AuditRecordItem
from xuat_nhaphang.models import SanPham


def seed_audits():
    if AuditRecord.objects.exists():
        print("Audit data already exists. Skip seeding.")
        return

    products = list(SanPham.objects.order_by("id"))
    users = list(User.objects.filter(is_active=True).order_by("id"))
    if not products:
        print("No products found. Seed products first.")
        return
    if not users:
        print("No active users found. Seed users first.")
        return

    samples = [
        {
            "created_by": users[0],
            "created_at": timezone.now() - timedelta(days=2, hours=3),
            "status": AuditRecord.STATUS_COMPLETED,
            "note": "Kiem ke dinh ky dau thang.",
            "diffs": {0: 0, 1: -2, 2: 3, 3: 0, 4: 1},
            "reasons": {
                1: "Hang loi trong kho",
                2: "Ton thuc te cao hon so lieu he thong",
                4: "Nhap bo sung chua cap nhat kip",
            },
        },
        {
            "created_by": users[1] if len(users) > 1 else users[0],
            "created_at": timezone.now() - timedelta(days=1, hours=5),
            "status": AuditRecord.STATUS_DRAFT,
            "note": "Phieu luu tam cho kho noi that.",
            "diffs": {0: 1, 1: 0, 2: 0, 3: -4, 4: 0},
            "reasons": {
                0: "Dem lai thuc te tang 1",
                3: "Chenh lech can doi chieu phieu xuat",
            },
        },
        {
            "created_by": users[2] if len(users) > 2 else users[0],
            "created_at": timezone.now() - timedelta(hours=6),
            "status": AuditRecord.STATUS_COMPLETED,
            "note": "Kiem ke dot xuat sau giao hang.",
            "diffs": {0: 0, 1: 0, 2: -1, 3: 2, 4: 0},
            "reasons": {
                2: "Thieu 1 don vi sau kiem tra",
                3: "Thu hoi hang tra ve",
            },
        },
    ]

    for sample in samples:
        audit = AuditRecord.objects.create(
            created_by=sample["created_by"],
            created_at=sample["created_at"],
            status=sample["status"],
            note=sample["note"],
        )
        for index, product in enumerate(products):
            diff = sample["diffs"].get(index, 0)
            AuditRecordItem.objects.create(
                audit_record=audit,
                san_pham=product,
                ton_kho=product.so_luong_ton,
                so_luong_thuc_te=product.so_luong_ton + diff,
                ly_do=sample["reasons"].get(index, ""),
            )
        print(f"Created {audit.ma_phieu_kiem_ke}")


if __name__ == "__main__":
    seed_audits()
