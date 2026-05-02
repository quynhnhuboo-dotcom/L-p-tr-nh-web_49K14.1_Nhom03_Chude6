import os
import sys
import django
from django.utils import timezone

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import PurchaseOrder, SanPham, NhaCungCap, PurchaseOrderItem

try:
    ncc = NhaCungCap.objects.first()
    sp = SanPham.objects.first()
    
    if not ncc or not sp:
        print("Error: Need at least one NCC and one SanPham")
        sys.exit(1)
        
    po = PurchaseOrder.objects.create(
        nha_cung_cap=ncc,
        ngay_du_kien_nhan=timezone.now().date(),
        ghi_chu="Test creation"
    )
    
    PurchaseOrderItem.objects.create(
        purchase_order=po,
        san_pham=sp,
        so_luong_dat=10,
        don_gia=100000
    )
    
    print(f"Successfully created PO: {po.ma_don_hang}")
    print(f"PO Count now: {PurchaseOrder.objects.count()}")

except Exception as e:
    print(f"Error during creation: {str(e)}")
