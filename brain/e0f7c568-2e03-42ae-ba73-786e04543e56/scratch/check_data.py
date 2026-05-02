import os
import django
import sys

# Thêm thư mục hiện tại vào sys.path để Django tìm thấy module ltw_3
sys.path.append(os.getcwd())
# Cấu hình UTF-8 cho stdout để in tiếng Việt
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import GoodsIssue, GoodsIssueItem
from django.db.models import Count

print("--- Kiểm tra Phiếu xuất kho ---")
issues = GoodsIssue.objects.all()
print(f"Tổng số phiếu xuất: {issues.count()}")

sale_issues = issues.filter(ly_do_xuat='XUAT_BAN')
print(f"Số phiếu xuất với lý do 'XUAT_BAN': {sale_issues.count()}")

if sale_issues.exists():
    for issue in sale_issues:
        print(f"Phiếu: {issue.ma_phieu_xuat}, Ngày: {issue.ngay_xuat}, Lý do: {issue.ly_do_xuat}")
        items = GoodsIssueItem.objects.filter(goods_issue=issue)
        print(f"  - Số lượng mặt hàng: {items.count()}")
else:
    print("KHÔNG có phiếu xuất bán nào trong hệ thống.")

print("\n--- Kiểm tra tất cả lý do xuất đang có ---")
reasons = issues.values('ly_do_xuat').annotate(total=Count('id'))
for r in reasons:
    print(f"Lý do: {r['ly_do_xuat']}, Số lượng: {r['total']}")
