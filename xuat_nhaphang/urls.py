from django.urls import path
from . import views

app_name = 'xuat_nhaphang'

urlpatterns = [
    path('phieu-xuat-kho/', views.phieu_xuat_kho, name='phieu_xuat_kho'),
    path('tao-phieu-xuat-moi/', views.tao_phieu_xuat_kho, name='tao_phieu_xuat_moi'),
    path('tao-phieu-xuat/<str:ma_don>/', views.tao_phieu_xuat_kho, name='tao_phieu_xuat'),
    path('don-dat-hang-khach-hang/', views.don_dat_hang_khach_hang, name='don_dat_hang_khach_hang'),
    path('don-dat-hang-khach-hang/tao-moi/', views.tao_don_hang, name='tao_don_hang'),
    path('don-dat-hang-khach-hang/edit/<str:ma_don>/', views.edit_order, name='edit_order'),
    path('phieu-nhap-kho/', views.phieu_nhap_kho, name='phieu_nhap_kho'),
    path('tao-phieu-nhap/', views.tao_phieu_nhap, name='tao_phieu_nhap'),
    path('don-dat-hang-nha-cung-cap/', views.don_dat_hang_nha_cung_cap, name='don_dat_hang_nha_cung_cap'),
]
