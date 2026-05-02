from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from quanlynhacungcap.models import NhaCungCap

class DongSanPham(models.Model):
    ma_dong = models.CharField(max_length=20, unique=True, blank=True, verbose_name="Mã dòng sản phẩm")
    ten_dong = models.CharField(max_length=100, verbose_name="Tên dòng sản phẩm")
    mo_ta = models.TextField(blank=True, null=True, verbose_name="Mô tả")
    loai_son = models.ForeignKey('LoaiSon', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Loại sơn")

    def save(self, *args, **kwargs):
        if not self.ma_dong:
            last_dong = DongSanPham.objects.all().order_by('id').last()
            if not last_dong:
                self.ma_dong = 'D01'
            else:
                try:
                    last_id = int(last_dong.ma_dong[1:])
                    self.ma_dong = f'D{last_id + 1:02d}'
                except (ValueError, IndexError):
                    self.ma_dong = f'D{last_dong.id + 1:02d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ma_dong} - {self.ten_dong}"

class LoaiSon(models.Model):
    ten_loai = models.CharField(max_length=100, verbose_name="Tên loại sơn") # Nội thất/Ngoại thất

    def __str__(self):
        return self.ten_loai

class DungTich(models.Model):
    ten_dung_tich = models.CharField(max_length=50, verbose_name="Dung tích") # 1L, 5L, 18L...

    def __str__(self):
        return self.ten_dung_tich

class DonViTinh(models.Model):
    ten_dvt = models.CharField(max_length=50, verbose_name="Đơn vị tính") # Thùng, Lon, Bộ...

    def __str__(self):
        return self.ten_dvt

class MauSon(models.Model):
    TRANG_THAI_CHOICES = [
        ('HOAT_DONG', 'Đang hoạt động'),
        ('NGUNG_HOAT_DONG', 'Ngừng hoạt động'),
    ]
    ma_mau = models.CharField(max_length=50, unique=True, blank=True, verbose_name="Mã định danh màu")
    ten_mau = models.CharField(max_length=100, verbose_name="Tên màu")
    hex_code = models.CharField(max_length=7, default="#FFFFFF", verbose_name="Mã màu Hex")
    mo_ta = models.TextField(blank=True, null=True, verbose_name="Mô tả màu sắc")
    loai_son = models.ForeignKey(LoaiSon, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Loại sơn áp dụng")
    trang_thai = models.CharField(max_length=20, choices=TRANG_THAI_CHOICES, default='HOAT_DONG', verbose_name="Trạng thái")

    def save(self, *args, **kwargs):
        if not self.ma_mau:
            import datetime
            year = datetime.datetime.now().year
            last_mau = MauSon.objects.all().order_by('id').last()
            next_id = 1 if not last_mau else last_mau.id + 1
            self.ma_mau = f"ALX-COL-{year}-{next_id:03d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ma_mau} - {self.ten_mau}"

class SanPham(models.Model):
    ma_san_pham = models.CharField(max_length=50, unique=True, blank=True, verbose_name="Mã sản phẩm")
    ten_san_pham = models.CharField(max_length=255, verbose_name="Tên sản phẩm")
    ten_phan_biet = models.CharField(max_length=100, blank=True, null=True, verbose_name="Tên phân biệt")
    dong_san_pham = models.ForeignKey(DongSanPham, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Dòng sản phẩm")
    loai_son = models.ForeignKey(LoaiSon, on_delete=models.CASCADE, verbose_name="Loại sơn")
    dung_tich = models.ForeignKey(DungTich, on_delete=models.CASCADE, verbose_name="Dung tích")
    don_vi_tinh = models.ForeignKey(DonViTinh, on_delete=models.CASCADE, verbose_name="Đơn vị tính")
    mau_son = models.ForeignKey(MauSon, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Màu sơn")
    don_gia_nhap = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Đơn giá nhập")
    ti_le_loi_nhuan = models.DecimalField(max_digits=5, decimal_places=2, default=25, verbose_name="Tỷ lệ lợi nhuận (%)")
    so_luong_ton = models.IntegerField(default=0, verbose_name="Số lượng tồn")
    muc_ton_kho_to_thieu = models.IntegerField(default=10, verbose_name="Mức tồn kho tối thiểu")
    ma_lo = models.CharField(max_length=50, blank=True, null=True, verbose_name="Mã lô")

    @property
    def gia_ban(self):
        from decimal import Decimal
        return self.don_gia_nhap * (1 + self.ti_le_loi_nhuan / Decimal('100'))

    def save(self, *args, **kwargs):
        # Generate ma_san_pham: ma_dong + ma_mau + ten_phan_biet
        if not self.ma_san_pham:
            ma_dong = self.dong_san_pham.ma_dong if self.dong_san_pham else "XX"
            ma_mau = self.mau_son.ma_mau if self.mau_son else "000"
            prefix = f"{ma_dong}{ma_mau}"
            
            # Use ten_phan_biet or a sequence number
            if self.ten_phan_biet:
                # Sanitize ten_phan_biet to be alphanumeric
                import re
                clean_name = re.sub(r'[^A-Z0-9]', '', self.ten_phan_biet.upper())
                self.ma_san_pham = f"{prefix}{clean_name}"
            else:
                last_p = SanPham.objects.filter(ma_san_pham__startswith=prefix).order_by('id').last()
                if last_p and len(last_p.ma_san_pham) > len(prefix):
                    try:
                        last_num = int(last_p.ma_san_pham[len(prefix):])
                        self.ma_san_pham = f"{prefix}{last_num + 1:02d}"
                    except ValueError:
                        self.ma_san_pham = f"{prefix}{SanPham.objects.count() + 1:02d}"
                else:
                    self.ma_san_pham = f"{prefix}01"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ma_san_pham} - {self.ten_san_pham}"

class CustomerOrder(models.Model):
    TRANG_THAI_CHOICES = [
        ('CHO_XU_LY', 'Chờ xử lý'),
        ('DA_XUAT_1_PHAN', 'Đã xuất 1 phần'),
        ('DA_XUAT', 'Đã xuất'),
        ('HUY', 'Đã hủy'),
    ]
    ma_don = models.CharField(max_length=20, unique=True, verbose_name="Mã đơn")
    ten_khach_hang = models.CharField(max_length=255, verbose_name="Tên khách hàng")
    so_dien_thoai = models.CharField(max_length=20, verbose_name="Số điện thoại")
    dia_chi = models.TextField(verbose_name="Địa chỉ")
    ngay_dat = models.DateTimeField(default=timezone.now, verbose_name="Ngày đặt hàng")
    ghi_chu = models.TextField(blank=True, null=True, verbose_name="Ghi chú")
    trang_thai = models.CharField(max_length=20, choices=TRANG_THAI_CHOICES, default='CHO_XU_LY', verbose_name="Trạng thái")

    def get_total_value(self):
        return sum(item.thanh_tien for item in self.items.all())

    def get_total_quantity(self):
        return sum(item.so_luong for item in self.items.all())

    def get_shipped_quantity(self):
        from django.db.models import Sum
        shipped = GoodsIssueItem.objects.filter(goods_issue__ma_don_hang_tham_chieu=self.ma_don).aggregate(total=Sum('so_luong_xuat'))['total'] or 0
        return shipped

    def __str__(self):
        return self.ma_don

    def save(self, *args, **kwargs):
        if not self.ma_don:
            date_str = timezone.now().strftime('%y%m%d')
            last_order = CustomerOrder.objects.filter(ma_don__startswith=f'ORD{date_str}').order_by('-ma_don').first()
            if last_order:
                last_num = int(last_order.ma_don[9:])
                new_num = last_num + 1
            else:
                new_num = 1
            self.ma_don = f'ORD{date_str}{new_num:02d}'
        super().save(*args, **kwargs)

class CustomerOrderItem(models.Model):
    customer_order = models.ForeignKey(CustomerOrder, related_name='items', on_delete=models.CASCADE)
    san_pham = models.ForeignKey(SanPham, on_delete=models.CASCADE, verbose_name="Sản phẩm")
    don_gia = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Đơn giá")
    so_luong = models.IntegerField(verbose_name="Số lượng")
    chiet_khau = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="Chiết khấu (%)")
    thanh_tien = models.DecimalField(max_digits=15, decimal_places=2, verbose_name="Thành tiền")

    def save(self, *args, **kwargs):
        from decimal import Decimal
        self.thanh_tien = (self.don_gia * self.so_luong) * (Decimal('1') - self.chiet_khau / Decimal('100'))
        super().save(*args, **kwargs)

class PurchaseOrder(models.Model):
    TRANG_THAI_CHOICES = [
        ('CHO_GIAO', 'Chờ giao'),
        ('DA_NHAN', 'Đã nhận hàng'),
        ('DA_HUY', 'Đã hủy'),
    ]
    ma_don_hang = models.CharField(max_length=20, unique=True, verbose_name="Mã đơn hàng")
    nha_cung_cap = models.ForeignKey(NhaCungCap, on_delete=models.CASCADE, verbose_name="Nhà cung cấp")
    ngay_dat = models.DateField(default=timezone.now, verbose_name="Ngày đặt")
    ngay_du_kien_nhan = models.DateField(verbose_name="Ngày dự kiến nhận")
    trang_thai = models.CharField(max_length=20, choices=TRANG_THAI_CHOICES, default='CHO_GIAO', verbose_name="Trạng thái")
    ghi_chu = models.TextField(blank=True, null=True, verbose_name="Ghi chú")

    def __str__(self):
        return self.ma_don_hang

    def save(self, *args, **kwargs):
        if not self.ma_don_hang:
            date_str = timezone.now().strftime('%y%m%d')
            last_po = PurchaseOrder.objects.filter(ma_don_hang__startswith=f'PO{date_str}').order_by('-ma_don_hang').first()
            if last_po:
                last_num = int(last_po.ma_don_hang[8:])
                new_num = last_num + 1
            else:
                new_num = 1
            self.ma_don_hang = f'PO{date_str}{new_num:02d}'
        super().save(*args, **kwargs)

class PurchaseOrderItem(models.Model):
    purchase_order = models.ForeignKey(PurchaseOrder, related_name='items', on_delete=models.CASCADE)
    san_pham = models.ForeignKey(SanPham, on_delete=models.CASCADE, verbose_name="Sản phẩm")
    so_luong_dat = models.IntegerField(verbose_name="Số lượng đặt")
    don_gia = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Đơn giá")
    chiet_khau = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="Chiết khấu (%)")
    thanh_tien = models.DecimalField(max_digits=15, decimal_places=2, verbose_name="Thành tiền")

    def save(self, *args, **kwargs):
        from decimal import Decimal
        self.thanh_tien = (self.so_luong_dat * self.don_gia) * (Decimal('1') - self.chiet_khau / Decimal('100'))
        super().save(*args, **kwargs)

class GoodsReceipt(models.Model):
    TRANG_THAI_CHOICES = [
        ('BAN_NHAP', 'Bản nháp'),
        ('DA_NHAP_KHO', 'Đã nhập kho'),
    ]
    ma_phieu_nhap = models.CharField(max_length=20, unique=True, verbose_name="Mã phiếu nhập")
    ma_don_hang_tham_chieu = models.ForeignKey(PurchaseOrder, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Đơn hàng tham chiếu")
    nha_cung_cap = models.ForeignKey(NhaCungCap, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Nhà cung cấp")
    nguoi_lap_phieu = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Người lập phiếu")
    ngay_nhap = models.DateTimeField(default=timezone.now, verbose_name="Ngày nhập")
    trang_thai = models.CharField(max_length=20, choices=TRANG_THAI_CHOICES, default='DA_NHAP_KHO', verbose_name="Trạng thái")
    thue_vat = models.DecimalField(max_digits=5, decimal_places=2, default=10, verbose_name="Thuế VAT (%)")
    chung_tu_file = models.FileField(upload_to='receipt_docs/', null=True, blank=True, verbose_name="Chứng từ đi kèm")
    ghi_chu = models.TextField(blank=True, null=True, verbose_name="Ghi chú")

    def __str__(self):
        return self.ma_phieu_nhap

    def save(self, *args, **kwargs):
        if not self.ma_phieu_nhap:
            date_str = timezone.now().strftime('%y%m%d')
            last_gr = GoodsReceipt.objects.filter(ma_phieu_nhap__startswith=f'GR{date_str}').order_by('-ma_phieu_nhap').first()
            if last_gr:
                last_num = int(last_gr.ma_phieu_nhap[8:])
                new_num = last_num + 1
            else:
                new_num = 1
            self.ma_phieu_nhap = f'GR{date_str}{new_num:02d}'
        super().save(*args, **kwargs)

class GoodsReceiptItem(models.Model):
    BAO_BI_CHOICES = [
        ('BINH_THUONG', 'Bình thường'),
        ('MOP_MEO', 'Móp méo'),
        ('RO_RI', 'Rò rỉ'),
    ]
    goods_receipt = models.ForeignKey(GoodsReceipt, related_name='items', on_delete=models.CASCADE)
    san_pham = models.ForeignKey(SanPham, on_delete=models.CASCADE, verbose_name="Sản phẩm")
    ma_mau = models.CharField(max_length=50, blank=True, null=True, verbose_name="Mã màu")
    so_luong_thuc_nhan = models.IntegerField(verbose_name="Số lượng thực nhận")
    don_gia = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Đơn giá")
    chiet_khau = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="Chiết khấu (%)")
    tinh_trang_bao_bi = models.CharField(max_length=20, choices=BAO_BI_CHOICES, default='BINH_THUONG', verbose_name="Tình trạng bao bì")
    ma_lo_san_xuat = models.CharField(max_length=50, verbose_name="Mã lô sản xuất")
    ngay_san_xuat = models.DateField(null=True, blank=True, verbose_name="Ngày sản xuất")
    han_su_dung = models.DateField(verbose_name="Hạn sử dụng")
    ghi_chu_kiem_tra = models.TextField(blank=True, null=True, verbose_name="Ghi chú kiểm tra")

    def save(self, *args, **kwargs):
        # Update stock when receiving goods
        if not self.pk: # Only on creation
            if self.goods_receipt.trang_thai == 'DA_NHAP_KHO':
                self.san_pham.so_luong_ton += self.so_luong_thuc_nhan
                # Automatically update the product's cost price to the latest received price
                self.san_pham.don_gia_nhap = self.don_gia
                # Update the product's latest batch code
                self.san_pham.ma_lo = self.ma_lo_san_xuat
                self.san_pham.save()
        super().save(*args, **kwargs)

class GoodsIssue(models.Model):
    LY_DO_CHOICES = [
        ('XUAT_BAN', 'Xuất bán'),
        ('XUAT_CHUYEN_NOI_BO', 'Xuất chuyển nội bộ'),
        ('XUAT_TRA_HANG', 'Xuất trả hàng'),
    ]
    ma_phieu_xuat = models.CharField(max_length=20, unique=True, verbose_name="Mã phiếu xuất")
    ma_don_hang_tham_chieu = models.CharField(max_length=20, blank=True, null=True, verbose_name="Đơn hàng tham chiếu")
    khach_hang_id = models.CharField(max_length=255, verbose_name="Khách hàng/Đại lý")
    so_dien_thoai = models.CharField(max_length=20, blank=True, null=True, verbose_name="Số điện thoại")
    dia_chi = models.TextField(blank=True, null=True, verbose_name="Địa chỉ")
    ngay_xuat = models.DateTimeField(default=timezone.now, verbose_name="Ngày xuất")
    ly_do_xuat = models.CharField(max_length=50, choices=LY_DO_CHOICES, verbose_name="Lý do xuất")
    ghi_chu = models.TextField(blank=True, null=True, verbose_name="Ghi chú")

    def __str__(self):
        return self.ma_phieu_xuat

    @property
    def has_delivery_order(self):
        return hasattr(self, 'don_giao_hang')

    def save(self, *args, **kwargs):
        if not self.ma_phieu_xuat:
            date_str = timezone.now().strftime('%y%m%d')
            last_gi = GoodsIssue.objects.filter(ma_phieu_xuat__startswith=f'GI{date_str}').order_by('-ma_phieu_xuat').first()
            if last_gi:
                last_num = int(last_gi.ma_phieu_xuat[8:])
                new_num = last_num + 1
            else:
                new_num = 1
            self.ma_phieu_xuat = f'GI{date_str}{new_num:02d}'
        super().save(*args, **kwargs)

class GoodsIssueItem(models.Model):
    goods_issue = models.ForeignKey(GoodsIssue, related_name='items', on_delete=models.CASCADE)
    san_pham = models.ForeignKey(SanPham, on_delete=models.CASCADE, verbose_name="Sản phẩm")
    ma_mau = models.CharField(max_length=50, verbose_name="Mã màu")
    so_luong_xuat = models.IntegerField(verbose_name="Số lượng xuất")
    don_gia = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Đơn giá")
    chiet_khau = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="Chiết khấu (%)")
    so_lo_xuat = models.CharField(max_length=50, blank=True, null=True, verbose_name="Số lô xuất")

    def save(self, *args, **kwargs):
        # Validate stock is handled in views/forms, but here we update it
        if not self.pk:
            if self.san_pham.so_luong_ton < self.so_luong_xuat:
                raise ValueError(f"Không đủ tồn kho cho sản phẩm {self.san_pham.ten_san_pham}")
            self.san_pham.so_luong_ton -= self.so_luong_xuat
            self.san_pham.save()
        super().save(*args, **kwargs)
