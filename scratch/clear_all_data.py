import os
import sys
import django

sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import (
    SanPham, DongSanPham, LoaiSon, DungTich, DonViTinh, MauSon,
    CustomerOrder, CustomerOrderItem, PurchaseOrder, PurchaseOrderItem,
    GoodsReceipt, GoodsReceiptItem, GoodsIssue, GoodsIssueItem
)
from quanlynhacungcap.models import NhaCungCap
from quanlykiemke.models import AuditRecord, AuditRecordItem

def clear_data():
    print("Deleting data...")
    
    # Items first (due to foreign keys)
    CustomerOrderItem.objects.all().delete()
    PurchaseOrderItem.objects.all().delete()
    GoodsReceiptItem.objects.all().delete()
    GoodsIssueItem.objects.all().delete()
    AuditRecordItem.objects.all().delete()
    
    # Parent records
    CustomerOrder.objects.all().delete()
    PurchaseOrder.objects.all().delete()
    GoodsReceipt.objects.all().delete()
    GoodsIssue.objects.all().delete()
    AuditRecord.objects.all().delete()
    
    # Master data
    SanPham.objects.all().delete()
    DongSanPham.objects.all().delete()
    LoaiSon.objects.all().delete()
    DungTich.objects.all().delete()
    DonViTinh.objects.all().delete()
    MauSon.objects.all().delete()
    NhaCungCap.objects.all().delete()
    
    print("All data cleared successfully.")

if __name__ == "__main__":
    clear_data()
