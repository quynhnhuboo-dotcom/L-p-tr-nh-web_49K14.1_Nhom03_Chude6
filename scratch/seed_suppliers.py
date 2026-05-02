import os
import sys
import django

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ltw_3.settings')
django.setup()

from quanlynhacungcap.models import NhaCungCap

suppliers = [
    {
        "ten_ncc": "Công ty TNHH Hóa chất Việt Đức",
        "so_dien_thoai": "02431234567",
        "email": "contact@vietduc.vn",
        "dia_chi": "KCN Quế Võ, Bắc Ninh"
    },
    {
        "ten_ncc": "Tập đoàn Sơn AkzoNobel Việt Nam",
        "so_dien_thoai": "02838234567",
        "email": "support@akzonobel.com.vn",
        "dia_chi": "Lầu 12, Tòa nhà Bitexco, TP. HCM"
    },
    {
        "ten_ncc": "Công ty CP Bột màu Á Âu",
        "so_dien_thoai": "02439876543",
        "email": "info@aaupigments.com",
        "dia_chi": "KCN Đình Vũ, Hải Phòng"
    },
    {
        "ten_ncc": "Nhà máy Hóa chất Hà Nội",
        "so_dien_thoai": "02437654321",
        "email": "sales@hanoichem.vn",
        "dia_chi": "Thượng Đình, Thanh Xuân, Hà Nội"
    },
    {
        "ten_ncc": "Công ty TNHH Nhựa Tiền Phong",
        "so_dien_thoai": "02253813979",
        "email": "contact@nhuatienphong.vn",
        "dia_chi": "2 Đặng Đạo, Hải Phòng"
    },
    {
        "ten_ncc": "Công ty CP Dung môi Sài Gòn",
        "so_dien_thoai": "02837442111",
        "email": "info@saigonsolvent.vn",
        "dia_chi": "KCN Cát Lái, Quận 2, TP. HCM"
    },
    {
        "ten_ncc": "Tập đoàn Hóa chất Đức Giang",
        "so_dien_thoai": "02438271620",
        "email": "office@ducgiangchem.vn",
        "dia_chi": "18 Ngõ 44, Phố Đức Giang, Long Biên, Hà Nội"
    },
    {
        "ten_ncc": "Công ty TNHH Hóa chất và Thiết bị Khoa học",
        "so_dien_thoai": "02435567890",
        "email": "tech@chemscience.vn",
        "dia_chi": "Nguyễn Xiển, Thanh Xuân, Hà Nội"
    },
    {
        "ten_ncc": "Đại lý Phân phối Sơn Miền Bắc",
        "so_dien_thoai": "0987654321",
        "email": "distributor.north@alexpaint.vn",
        "dia_chi": "Vĩnh Tuy, Hai Bà Trưng, Hà Nội"
    },
    {
        "ten_ncc": "Tổng kho Phụ gia Xây dựng Miền Nam",
        "so_dien_thoai": "0909888999",
        "email": "south.warehouse@construction.vn",
        "dia_chi": "KCN Sóng Thần, Bình Dương"
    }
]

for s in suppliers:
    NhaCungCap.objects.get_or_create(
        ten_ncc=s['ten_ncc'],
        defaults={
            'so_dien_thoai': s['so_dien_thoai'],
            'email': s['email'],
            'dia_chi': s['dia_chi']
        }
    )

print("Successfully added 10 sample suppliers.")
