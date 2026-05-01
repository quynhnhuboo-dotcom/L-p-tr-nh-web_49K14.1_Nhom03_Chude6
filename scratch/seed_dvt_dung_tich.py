import os
import sys
import django

sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import DonViTinh, DungTich

def seed_data():
    DonViTinh.objects.all().delete()
    DungTich.objects.all().delete()

    dvt_list = ["Thùng", "Lon"]
    for ten in dvt_list:
        DonViTinh.objects.get_or_create(ten_dvt=ten)
    
    dung_tich_list = ["1L", "5L", "15L"]
    for ten in dung_tich_list:
        DungTich.objects.get_or_create(ten_dung_tich=ten)

if __name__ == "__main__":
    seed_data()
