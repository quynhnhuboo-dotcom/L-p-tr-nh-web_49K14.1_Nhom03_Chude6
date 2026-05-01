import os
import sys
import django

sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import LoaiSon

def seed_loai_son():
    # Delete existing to ensure exact names
    LoaiSon.objects.all().delete()
    
    loai_list = [
        "Sơn ngoại thất",
        "Sơn nội thất",
        "Sơn chống thấm",
        "Sơn chuyên dụng",
        "Bột bả mastic"
    ]
    print("Updating LoaiSon with exact names...")
    for ten in loai_list:
        obj, created = LoaiSon.objects.get_or_create(ten_loai=ten)
    print("Done!")

if __name__ == "__main__":
    seed_loai_son()
