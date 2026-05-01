import os
import django
import random
from django.utils import timezone
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import CustomerOrder, CustomerOrderItem, SanPham

def create_samples():
    # Get some products
    products = list(SanPham.objects.all())
    if not products:
        print("No products found. Please create some products first.")
        return

    # Sample Customers
    customers = [
        {"name": "Nguyễn Văn A", "phone": "0908 123 456", "address": "123 Đường Công Nghiệp, KCN Sóng Thần", "status": "CHO_XU_LY"},
        {"name": "Trần Thị B", "phone": "0912 345 678", "address": "456 Đại lộ Hòa Bình, TP.HCM", "status": "DA_XUAT_1_PHAN"},
        {"name": "Công ty TNHH Xây dựng Trường Thành", "phone": "028 3344 5566", "address": "Khu công nghiệp VSIP, Bình Dương", "status": "DA_XUAT"},
        {"name": "Lê Văn C", "phone": "0987 654 321", "address": "789 Đường Lê Lợi, Đà Nẵng", "status": "HUY"},
    ]

    # Clear existing sample data to avoid duplicates if ma_don logic is simple
    # CustomerOrder.objects.all().delete()

    for cust in customers:
        order = CustomerOrder.objects.create(
            ten_khach_hang=cust['name'],
            so_dien_thoai=cust['phone'],
            dia_chi=cust['address'],
            trang_thai=cust['status'],
            ghi_chu="Dữ liệu mẫu để kiểm tra tính năng chỉnh sửa.",
            ngay_dat=timezone.now()
        )
        
        # Add 1-3 random items
        num_items = random.randint(1, 3)
        for _ in range(num_items):
            sp = random.choice(products)
            CustomerOrderItem.objects.create(
                customer_order=order,
                san_pham=sp,
                so_luong=random.randint(5, 50),
                don_gia=sp.don_gia_nhap * Decimal('1.2') # Fixed Decimal multiplication
            )
        
        print(f"Created order {order.ma_don} for {cust['name']}")

if __name__ == "__main__":
    create_samples()
