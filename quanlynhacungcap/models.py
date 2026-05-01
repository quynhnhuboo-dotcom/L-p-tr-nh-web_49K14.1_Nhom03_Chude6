from django.db import models

class NhaCungCap(models.Model):
    TRANG_THAI_CHOICES = [
        ('HOP_TAC', 'Hợp tác'),
        ('NGUNG_HOP_TAC', 'Ngừng hợp tác'),
    ]
    ma_ncc = models.CharField(max_length=50, unique=True, blank=True, verbose_name="Mã nhà cung cấp")
    ten_ncc = models.CharField(max_length=255, verbose_name="Tên nhà cung cấp")
    dia_chi = models.TextField(blank=True, null=True, verbose_name="Địa chỉ")
    so_dien_thoai = models.CharField(max_length=20, blank=True, null=True, verbose_name="Số điện thoại")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")
    trang_thai = models.CharField(max_length=20, choices=TRANG_THAI_CHOICES, default='HOP_TAC', blank=True, verbose_name="Trạng thái")

    def save(self, *args, **kwargs):
        if not self.ma_ncc:
            last_ncc = NhaCungCap.objects.all().order_by('id').last()
            if not last_ncc:
                self.ma_ncc = 'NCC_01'
            else:
                try:
                    # Try to extract the number from the last ma_ncc
                    last_id = int(last_ncc.ma_ncc.split('_')[-1])
                    self.ma_ncc = f'NCC_{last_id + 1:02d}'
                except (ValueError, IndexError):
                    self.ma_ncc = f'NCC_{last_ncc.id + 1:02d}'
        super(NhaCungCap, self).save(*args, **kwargs)

    def __str__(self):
        return f"{self.ma_ncc} - {self.ten_ncc}"

    class Meta:
        verbose_name = "Nhà cung cấp"
        verbose_name_plural = "Danh sách nhà cung cấp"
        ordering = ['-id']
