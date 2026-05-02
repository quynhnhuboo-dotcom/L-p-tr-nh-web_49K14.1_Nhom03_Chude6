import os
import sys
import django
import random
from datetime import datetime, timedelta
from django.utils import timezone

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import CustomerOrder, CustomerOrderItem, SanPham, GoodsIssue, GoodsReceipt, GoodsReceiptItem
from quanlynhacungcap.models import NhaCungCap
from trangchu.models import ActivityLog

def seed_may_data():
    print("Seeding sample data for May 2026...")
    
    # Get some products
    products = list(SanPham.objects.all())
    if not products:
        print("Error: No products found. Please run seed_loai_son.py and seed_colors.py first.")
        return

    # Clear existing May orders to avoid duplicates
    CustomerOrder.objects.filter(ngay_dat__month=5, ngay_dat__year=2026).delete()

    customers = ["Nguyễn Văn A", "Trần Thị B", "Lê Văn C", "Phạm Minh D", "Hoàng Anh E", "Vũ Hải F", "Đỗ Lan G"]
    addresses = ["Hà Nội", "Hải Phòng", "Đà Nẵng", "TP. HCM", "Cần Thơ", "Bình Dương", "Đồng Nai"]

    # 1. Create Customer Orders for May (4 weeks)
    now = timezone.now()
    may_start = now.replace(day=1, hour=0, minute=0, second=0)
    
    for i in range(20):  # 20 orders
        days_offset = random.randint(0, (now - may_start).days)
        order_date = may_start + timedelta(days=days_offset, hours=random.randint(8, 18))
        
        # Some are delivered, some are pending
        status = random.choice(['DA_XUAT', 'DA_XUAT', 'CHO_XU_LY', 'DA_XUAT_1_PHAN'])
        
        order = CustomerOrder.objects.create(
            ma_don=f"ORD-MAY-{i+1:03d}",
            ten_khach_hang=random.choice(customers),
            so_dien_thoai=f"0987{random.randint(100000, 999999)}",
            dia_chi=random.choice(addresses),
            ngay_dat=order_date,
            trang_thai=status
        )
        
        # Add 1-3 items
        for _ in range(random.randint(1, 3)):
            sp = random.choice(products)
            sl = random.randint(5, 20)
            from decimal import Decimal
            CustomerOrderItem.objects.create(
                customer_order=order,
                san_pham=sp,
                so_luong=sl,
                don_gia=sp.don_gia_nhap * Decimal('1.25')
            )
            
        # If DA_XUAT, create GoodsIssue
        if status == 'DA_XUAT':
            gi = GoodsIssue.objects.create(
                ma_phieu_xuat=f"GI-MAY-{i+1:03d}",
                ma_don_hang_tham_chieu=order,
                khach_hang_id=order.ten_khach_hang,
                dia_chi=order.dia_chi,
                ngay_xuat=order_date + timedelta(days=1),
                ghi_chu="Giao hàng thành công"
            )
            
            ActivityLog.objects.create(
                loai='XUAT_KHO',
                mo_ta=f"Xuất kho thành công đơn hàng {order.ma_don}",
                chi_tiet=f"Khách hàng: {order.ten_khach_hang}",
                thoi_gian=order_date + timedelta(days=1),
                nguoi_thuc_hien="Hệ thống"
            )

    # 2. Create some Activity Logs
    log_types = ['NHAP_KHO', 'XUAT_KHO', 'DON_HANG', 'NHA_CUNG_CAP', 'SAN_PHAM']
    descriptions = [
        "Nhập kho 100 thùng sơn Alex Ultra",
        "Cập nhật thông tin nhà cung cấp ABC",
        "Điều chỉnh tồn kho sản phẩm XYZ",
        "Tiếp nhận đơn đặt hàng mới từ đại lý",
        "Kiểm kê kho định kỳ tháng 5"
    ]
    
    for _ in range(10):
        ActivityLog.objects.create(
            loai=random.choice(log_types),
            mo_ta=random.choice(descriptions),
            thoi_gian=now - timedelta(hours=random.randint(1, 48)),
            nguoi_thuc_hien="Quản trị viên"
        )

    print(f"Successfully seeded May 2026 data.")

if __name__ == "__main__":
    seed_may_data()
