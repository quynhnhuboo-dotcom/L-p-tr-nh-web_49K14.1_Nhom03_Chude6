import os
import sys
import django

sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import LoaiSon

def seed_loai_son():
    loai_list = [
        "Nội thất",
        "Ngoại thất",
        "Chuyên dụng",
        "Chống thấm",
        "Bột bả"
    ]
    print("Seeding LoaiSon...")
    for ten in loai_list:
        obj, created = LoaiSon.objects.get_or_create(ten_loai=ten)
        print(f"{'Created' if created else 'Exists'}: {ten}")
    print("Done!")

if __name__ == "__main__":
    seed_loai_son()
