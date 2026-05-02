import os
import django
import sys

sys.path.append(os.getcwd())
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import GoodsIssue, GoodsIssueItem
from django.db.models import Sum

print("--- Chi tiết các mặt hàng trong tất cả Phiếu xuất ---")
items = GoodsIssueItem.objects.all()
print(f"Tổng số mặt hàng đã xuất: {items.count()}")

if items.exists():
    for item in items:
        issue = item.goods_issue
        print(f"Phiếu: {issue.ma_phieu_xuat} | SP: {item.san_pham.ten_san_pham} | SL: {item.so_luong_xuat} | Đơn giá: {item.don_gia}")
else:
    print("KHÔNG có mặt hàng nào được xuất trong database.")
