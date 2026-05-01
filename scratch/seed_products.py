import os
import sys
import django
import random

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from xuat_nhaphang.models import DongSanPham, SanPham, LoaiSon, MauSon, DonViTinh, DungTich

def seed_products():
    print("Starting product seeding...")
    
    # Ensure we have some colors
    mau_sons = list(MauSon.objects.all())
    if not mau_sons:
        print("Creating default colors...")
        mau_sons = [
            MauSon.objects.create(ma_mau="ALX-WHT", ten_mau="Trắng sứ", hex_code="#FFFFFF"),
            MauSon.objects.create(ma_mau="ALX-BLK", ten_mau="Đen tuyền", hex_code="#000000"),
            MauSon.objects.create(ma_mau="ALX-RED", ten_mau="Đỏ tươi", hex_code="#FF0000"),
            MauSon.objects.create(ma_mau="ALX-BLU", ten_mau="Xanh dương", hex_code="#0000FF"),
            MauSon.objects.create(ma_mau="ALX-YLW", ten_mau="Vàng nhạt", hex_code="#FFFF00"),
            MauSon.objects.create(ma_mau="ALX-GRN", ten_mau="Xanh lá", hex_code="#00FF00"),
        ]
        
    # Ensure we have some units and volumes
    don_vi_tinhs = list(DonViTinh.objects.all())
    if not don_vi_tinhs:
        don_vi_tinhs = [DonViTinh.objects.create(ten_dvt="Thùng"), DonViTinh.objects.create(ten_dvt="Lon")]
        
    dung_tichs = list(DungTich.objects.all())
    if not dung_tichs:
        dung_tichs = [DungTich.objects.create(ten_dung_tich="1L"), DungTich.objects.create(ten_dung_tich="5L"), DungTich.objects.create(ten_dung_tich="18L")]

    dongs = DongSanPham.objects.all()
    default_loai = LoaiSon.objects.first()
    
    count = 0
    for dong in dongs:
        loai = dong.loai_son or default_loai
        
        # Determine base price based on product line
        base_price = random.choice([250000, 350000, 450000, 550000, 850000, 1200000])
        
        for i in range(5):
            dvt = random.choice(don_vi_tinhs)
            dung_tich = random.choice(dung_tichs)
            mau = random.choice(mau_sons)
            
            # Generate distinguishing name
            ten_phan_biet = f"{mau.ten_mau} ({dvt.ten_dvt} {dung_tich.ten_dung_tich})"
            
            # Build full name
            ten_san_pham = f"{dong.ten_dong.upper()} {ten_phan_biet.upper()}"
            if loai and loai.ten_loai.upper() not in ten_san_pham:
                 ten_san_pham = f"{loai.ten_loai.upper()} {ten_san_pham}"
                 
            # Cost price logic
            don_gia_nhap = base_price
            if dung_tich.ten_dung_tich == "1L":
                don_gia_nhap = int(don_gia_nhap * 0.2)
            elif dung_tich.ten_dung_tich == "5L":
                don_gia_nhap = int(don_gia_nhap * 0.9)
            elif dung_tich.ten_dung_tich == "18L":
                don_gia_nhap = int(don_gia_nhap * 3.0)
                
            ti_le_loi_nhuan = random.choice([20, 25, 30, 35])
            muc_ton_kho_to_thieu = random.choice([10, 20, 50])
            
            # Generate ma_san_pham
            # D01-ALX-WHT-1L
            ma_san_pham = f"{dong.ma_dong}-{mau.ma_mau}-{dung_tich.ten_dung_tich}".upper()
            
            # Ensure unique SKU
            original_ma = ma_san_pham
            counter = 1
            while SanPham.objects.filter(ma_san_pham=ma_san_pham).exists():
                ma_san_pham = f"{original_ma}-{counter}"
                counter += 1
            
            SanPham.objects.create(
                ma_san_pham=ma_san_pham,
                ten_san_pham=ten_san_pham,
                ten_phan_biet=ten_phan_biet,
                dong_san_pham=dong,
                loai_son=loai,
                dung_tich=dung_tich,
                don_vi_tinh=dvt,
                mau_son=mau,
                don_gia_nhap=don_gia_nhap,
                ti_le_loi_nhuan=ti_le_loi_nhuan,
                muc_ton_kho_to_thieu=muc_ton_kho_to_thieu,
                so_luong_ton=random.randint(0, 100) # Give some initial stock for demo purposes
            )
            count += 1
            
    print(f"Successfully seeded {count} products!")

if __name__ == '__main__':
    seed_products()
