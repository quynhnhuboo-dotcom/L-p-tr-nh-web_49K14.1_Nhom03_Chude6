from django.db import models
from xuat_nhaphang.models import GoodsIssue
from django.utils import timezone

class DonGiaoHang(models.Model):
    TRANG_THAI_CHOICES = [
        ('DA_XUAT_KHO', 'Đã xuất kho'),
        ('DANG_GIAO', 'Đang giao hàng'),
        ('DA_GIAO', 'Giao hàng thành công'),
        ('HUY', 'Đã hủy'),
    ]
    ma_phieu_giao = models.CharField(max_length=20, unique=True, verbose_name="Mã phiếu giao")
    phieu_xuat_kho = models.OneToOneField(GoodsIssue, on_delete=models.CASCADE, related_name='don_giao_hang', verbose_name="Phiếu xuất kho")
    nguon_nhan = models.CharField(max_length=255, verbose_name="Nguồn nhận")
    ma_don = models.CharField(max_length=50, blank=True, null=True, verbose_name="Mã đơn")
    so_dien_thoai = models.CharField(max_length=20, blank=True, null=True, verbose_name="Số điện thoại")
    dia_chi = models.TextField(blank=True, null=True, verbose_name="Địa chỉ")
    ngay_dat_hang = models.DateTimeField(default=timezone.now, verbose_name="Ngày đặt hàng")
    ghi_chu = models.TextField(blank=True, null=True, verbose_name="Ghi chú")
    trang_thai = models.CharField(max_length=20, choices=TRANG_THAI_CHOICES, default='DA_XUAT_KHO', verbose_name="Trạng thái giao hàng")

    def __str__(self):
        return self.ma_phieu_giao

    @property
    def tong_gia_tri(self):
        total = 0
        if self.phieu_xuat_kho:
            for item in self.phieu_xuat_kho.items.all():
                total += float(item.don_gia) * item.so_luong_xuat * (1 - float(item.chiet_khau)/100)
        return total

    def save(self, *args, **kwargs):
        if not self.ma_phieu_giao:
            date_str = timezone.now().strftime('%y%m%d')
            last_dgh = DonGiaoHang.objects.filter(ma_phieu_giao__startswith=f'DO{date_str}').order_by('-ma_phieu_giao').first()
            if last_dgh:
                last_num = int(last_dgh.ma_phieu_giao[8:])
                new_num = last_num + 1
            else:
                new_num = 1
            self.ma_phieu_giao = f'DO{date_str}{new_num:02d}'
        super().save(*args, **kwargs)
