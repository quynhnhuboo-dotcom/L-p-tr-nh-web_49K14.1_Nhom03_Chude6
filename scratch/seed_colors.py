import os
import sys
import django

sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import MauSon

def seed_colors():
    colors_data = [
        ("Xanh Đại Dương (Ocean Blue)", "ALX-COL-2026-507", "#1B2668", "Ngoại thất siêu bóng", "HOAT_DONG"),
        ("Xám Ghi (Modern Grey)", "ALX-COL-2026-102", "#707173", "Chống nóng ngoại thất", "HOAT_DONG"),
        ("Trắng Sứ (Porcelain White)", "ALX-COL-2026-001", "#F2F3F4", "Tất cả dòng sơn", "HOAT_DONG"),
        ("Vàng Kem (Creamy Yellow)", "ALX-COL-2026-215", "#FDF4E3", "Ngoại thất Tomat", "HOAT_DONG"),
        ("Xanh Lá Thông (Pine Green)", "ALX-COL-2026-804", "#2D5A27", "Sơn chuyên dụng", "NGUNG_HOAT_DONG"),
        ("Nâu Đất (Terracotta)", "ALX-COL-2026-312", "#8E443D", "Ngoại thất tiêu chuẩn", "HOAT_DONG"),
        ("Hồng Tro (Ash Rose)", "ALX-COL-2026-408", "#B58B8D", "Nội thất cao cấp", "HOAT_DONG"),
    ]
    
    print("Seeding colors...")
    for ten, ma, hex_code, loai, trang_thai in colors_data:
        MauSon.objects.update_or_create(
            ma_mau=ma,
            defaults={
                'ten_mau': ten,
                'hex_code': hex_code,
                'mo_ta': loai,
                'trang_thai': trang_thai
            }
        )
        print(f"Added/Updated: {ma}")
    print("Done!")

if __name__ == "__main__":
    seed_colors()
