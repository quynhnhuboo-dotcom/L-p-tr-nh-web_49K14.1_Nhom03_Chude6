from django.contrib import admin
from .models import LoaiSon, DungTich, SanPham, PurchaseOrder, PurchaseOrderItem, GoodsReceipt, GoodsReceiptItem, GoodsIssue, GoodsIssueItem, CustomerOrder, CustomerOrderItem

class CustomerOrderItemInline(admin.TabularInline):
    model = CustomerOrderItem
    extra = 1

@admin.register(CustomerOrder)
class CustomerOrderAdmin(admin.ModelAdmin):
    list_display = ('ma_don', 'ten_khach_hang', 'ngay_dat', 'trang_thai')
    inlines = [CustomerOrderItemInline]

class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 1

@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ('ma_don_hang', 'nha_cung_cap', 'ngay_dat', 'trang_thai')
    inlines = [PurchaseOrderItemInline]

class GoodsReceiptItemInline(admin.TabularInline):
    model = GoodsReceiptItem
    extra = 1

@admin.register(GoodsReceipt)
class GoodsReceiptAdmin(admin.ModelAdmin):
    list_display = ('ma_phieu_nhap', 'ma_don_hang_tham_chieu', 'ngay_nhap', 'nguoi_lap_phieu')
    inlines = [GoodsReceiptItemInline]

class GoodsIssueItemInline(admin.TabularInline):
    model = GoodsIssueItem
    extra = 1

@admin.register(GoodsIssue)
class GoodsIssueAdmin(admin.ModelAdmin):
    list_display = ('ma_phieu_xuat', 'khach_hang_id', 'ngay_xuat', 'ly_do_xuat')
    inlines = [GoodsIssueItemInline]

admin.site.register(LoaiSon)
admin.site.register(DungTich)
admin.site.register(SanPham)
