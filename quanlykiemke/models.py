from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

from xuat_nhaphang.models import SanPham


class AuditRecord(models.Model):
    STATUS_DRAFT = "BAN_NHAP"
    STATUS_COMPLETED = "HOAN_THANH"
    STATUS_CHOICES = [
        (STATUS_DRAFT, "Lưu tạm"),
        (STATUS_COMPLETED, "Hoàn thành"),
    ]

    ma_phieu_kiem_ke = models.CharField(max_length=20, unique=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_records",
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    note = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.ma_phieu_kiem_ke

    @classmethod
    def generate_next_code(cls):
        last_record = cls.objects.order_by("-ma_phieu_kiem_ke").first()
        if last_record and last_record.ma_phieu_kiem_ke.startswith("MPK"):
            try:
                last_number = int(last_record.ma_phieu_kiem_ke[3:])
                next_number = last_number + 1
            except ValueError:
                next_number = 1
        else:
            next_number = 1
        return f"MPK{next_number:07d}"

    def save(self, *args, **kwargs):
        if not self.ma_phieu_kiem_ke:
            self.ma_phieu_kiem_ke = self.generate_next_code()
        super().save(*args, **kwargs)


class AuditRecordItem(models.Model):
    audit_record = models.ForeignKey(
        AuditRecord,
        related_name="items",
        on_delete=models.CASCADE,
    )
    san_pham = models.ForeignKey(SanPham, on_delete=models.CASCADE)
    ton_kho = models.IntegerField(default=0)
    so_luong_thuc_te = models.IntegerField(default=0)
    ly_do = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["id"]
        unique_together = ("audit_record", "san_pham")

    def __str__(self):
        return f"{self.audit_record.ma_phieu_kiem_ke} - {self.san_pham.ma_san_pham}"

    @property
    def chenh_lech(self):
        return self.so_luong_thuc_te - self.ton_kho
