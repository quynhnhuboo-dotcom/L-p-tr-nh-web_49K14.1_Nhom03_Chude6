"""
Script tao du lieu mau de kiem tra chuc nang tra cuu don hang.
Chay bang lenh: python scratch/seed_sample_order.py
"""
import os, sys, django

# Fix encoding for Vietnamese characters from DB
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from django.utils import timezone
from datetime import timedelta
from xuat_nhaphang.models import CustomerOrder, CustomerOrderItem, GoodsIssue, SanPham

san_pham = SanPham.objects.first()
if not san_pham:
    print("[LOI] Chua co san pham! Chay seed_products.py truoc.")
    sys.exit()

print(f"[OK] San pham: {san_pham.ma_san_pham} - {san_pham.ten_san_pham}")

# --- DON HANG 1: Da xuat kho ---
don1, c1 = CustomerOrder.objects.get_or_create(
    ma_don='ORD-DEMO-001',
    defaults={
        'ten_khach_hang': 'Nguyen Van Tung',
        'so_dien_thoai': '0905 123 456',
        'dia_chi': '15 Nguyen Hue, Phuong Phu Hoi, TP Hue',
        'ngay_dat': timezone.now() - timedelta(days=3),
        'trang_thai': 'DA_XUAT',
        'ghi_chu': 'Giao hang truoc 5h chieu',
    }
)
if c1:
    CustomerOrderItem.objects.create(
        customer_order=don1, san_pham=san_pham,
        don_gia=san_pham.gia_ban, so_luong=10,
        chiet_khau=0, thanh_tien=san_pham.gia_ban * 10,
    )
    GoodsIssue.objects.get_or_create(
        ma_phieu_xuat='GI-DEMO-001',
        defaults={
            'ma_don_hang_tham_chieu': don1.ma_don,
            'khach_hang_id': don1.ten_khach_hang,
            'so_dien_thoai': don1.so_dien_thoai,
            'dia_chi': don1.dia_chi,
            'ngay_xuat': timezone.now() - timedelta(days=2),
            'ly_do_xuat': 'XUAT_BAN',
            'ghi_chu': 'Xuat toan phan - don ORD-DEMO-001',
        }
    )
    print(f"[OK] Tao: {don1.ma_don} (Da xuat kho) + phieu xuat GI-DEMO-001")
else:
    print(f"[INFO] Da ton tai: {don1.ma_don}")

# --- DON HANG 2: Cho xu ly ---
don2, c2 = CustomerOrder.objects.get_or_create(
    ma_don='ORD-DEMO-002',
    defaults={
        'ten_khach_hang': 'Tran Thi Mai Lan',
        'so_dien_thoai': '0912 987 654',
        'dia_chi': '78 Ba Trieu, Phuong Thuan Thanh, TP Hue',
        'ngay_dat': timezone.now() - timedelta(hours=5),
        'trang_thai': 'CHO_XU_LY',
        'ghi_chu': 'Khach hang than thiet - uu tien',
    }
)
if c2:
    CustomerOrderItem.objects.create(
        customer_order=don2, san_pham=san_pham,
        don_gia=san_pham.gia_ban, so_luong=5,
        chiet_khau=5, thanh_tien=san_pham.gia_ban * 5 * 95 / 100,
    )
    print(f"[OK] Tao: {don2.ma_don} (Cho xu ly)")
else:
    print(f"[INFO] Da ton tai: {don2.ma_don}")

# --- DON HANG 3: Da xuat 1 phan ---
don3, c3 = CustomerOrder.objects.get_or_create(
    ma_don='ORD-DEMO-003',
    defaults={
        'ten_khach_hang': 'Le Cong Minh',
        'so_dien_thoai': '0888 555 222',
        'dia_chi': '32 Le Loi, Phuong Vinh Ninh, TP Hue',
        'ngay_dat': timezone.now() - timedelta(days=1),
        'trang_thai': 'DA_XUAT_1_PHAN',
        'ghi_chu': '',
    }
)
if c3:
    CustomerOrderItem.objects.create(
        customer_order=don3, san_pham=san_pham,
        don_gia=san_pham.gia_ban, so_luong=20,
        chiet_khau=0, thanh_tien=san_pham.gia_ban * 20,
    )
    GoodsIssue.objects.get_or_create(
        ma_phieu_xuat='GI-DEMO-002',
        defaults={
            'ma_don_hang_tham_chieu': don3.ma_don,
            'khach_hang_id': don3.ten_khach_hang,
            'so_dien_thoai': don3.so_dien_thoai,
            'dia_chi': don3.dia_chi,
            'ngay_xuat': timezone.now() - timedelta(hours=10),
            'ly_do_xuat': 'XUAT_BAN',
            'ghi_chu': 'Xuat dot 1 (10/20 san pham)',
        }
    )
    print(f"[OK] Tao: {don3.ma_don} (Da xuat 1 phan) + phieu xuat GI-DEMO-002")
else:
    print(f"[INFO] Da ton tai: {don3.ma_don}")

print()
print("=" * 55)
print(">>> CAC MA DON HANG DE TRA CUU THU TREN TRANG CHU:")
print("   ORD-DEMO-001  =>  Da xuat kho  (co log phieu xuat)")
print("   ORD-DEMO-002  =>  Cho xu ly")
print("   ORD-DEMO-003  =>  Da xuat 1 phan (co log phieu xuat)")
print("=" * 55)
