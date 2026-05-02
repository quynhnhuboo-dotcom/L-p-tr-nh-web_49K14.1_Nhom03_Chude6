from django.db import models
from django.utils import timezone

class ActivityLog(models.Model):
    LOAI_CHOICES = [
        ('NHAP_KHO', 'Nhập kho'),
        ('XUAT_KHO', 'Xuất kho'),
        ('DON_HANG', 'Đơn hàng'),
        ('NHA_CUNG_CAP', 'Nhà cung cấp'),
        ('SAN_PHAM', 'Sản phẩm'),
        ('KHAC', 'Khác'),
    ]
    loai = models.CharField(max_length=30, choices=LOAI_CHOICES, default='KHAC', verbose_name="Loại")
    mo_ta = models.TextField(verbose_name="Mô tả hoạt động")
    chi_tiet = models.TextField(blank=True, null=True, verbose_name="Chi tiết bổ sung")
    thoi_gian = models.DateTimeField(default=timezone.now, verbose_name="Thời gian")
    nguoi_thuc_hien = models.CharField(max_length=255, blank=True, null=True, verbose_name="Người thực hiện")
    doi_tuong_lien_quan = models.CharField(max_length=100, blank=True, null=True, verbose_name="Đối tượng liên quan (mã)")

    class Meta:
        ordering = ['-thoi_gian']
        verbose_name = "Lịch sử hoạt động"
        verbose_name_plural = "Lịch sử hoạt động"

    def __str__(self):
        return f"[{self.get_loai_display()}] {self.mo_ta[:60]}"
