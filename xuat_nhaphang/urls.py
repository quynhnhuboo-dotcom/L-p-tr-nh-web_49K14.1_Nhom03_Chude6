from django.urls import path
from . import views

app_name = 'xuat_nhaphang'

urlpatterns = [
    path('phieu-xuat-kho/', views.phieu_xuat_kho, name='phieu_xuat_kho'),
    path('tao-phieu-xuat-moi/', views.tao_phieu_xuat_kho, name='tao_phieu_xuat_moi'),
    path('tao-phieu-xuat/<str:ma_don>/', views.tao_phieu_xuat_kho, name='tao_phieu_xuat'),
    path('edit-phieu-xuat/<str:ma_phieu>/', views.edit_phieu_xuat_kho, name='edit_phieu_xuat'),
    path('don-dat-hang-khach-hang/', views.don_dat_hang_khach_hang, name='don_dat_hang_khach_hang'),
    path('don-dat-hang-khach-hang/tao-moi/', views.tao_don_hang, name='tao_don_hang'),
    path('don-dat-hang-khach-hang/edit/<str:ma_don>/', views.edit_order, name='edit_order'),
    path('don-dat-hang-khach-hang/delete/<str:ma_don>/', views.delete_order, name='delete_order'),
    path('phieu-xuat-kho/delete/<str:ma_phieu>/', views.delete_phieu_xuat, name='delete_phieu_xuat'),
    path('api/phieu-xuat-kho/<str:ma_phieu>/', views.api_get_phieu_xuat, name='api_get_phieu_xuat'),
    path('phieu-nhap-kho/', views.phieu_nhap_kho, name='phieu_nhap_kho'),
    path('tao-phieu-nhap/', views.tao_phieu_nhap, name='tao_phieu_nhap'),
    path('edit-phieu-nhap/<str:ma_phieu>/', views.edit_phieu_nhap_kho, name='edit_phieu_nhap_kho'),
    path('delete-phieu-nhap/<str:ma_phieu>/', views.delete_phieu_nhap, name='delete_phieu_nhap'),
    path('phieu-nhap-kho/export/pdf/<str:ma_phieu>/', views.export_receipt_pdf, name='export_receipt_pdf'),
    path('don-dat-hang-nha-cung-cap/', views.don_dat_hang_nha_cung_cap, name='don_dat_hang_nha_cung_cap'),
    path('don-dat-hang-nha-cung-cap/tao-moi/', views.tao_don_dat_hang_ncc, name='tao_don_dat_hang_ncc'),
    path('don-dat-hang-nha-cung-cap/edit/<str:ma_don>/', views.edit_don_dat_hang_ncc, name='edit_don_dat_hang_ncc'),
    path('don-dat-hang-nha-cung-cap/export/excel/<str:ma_don>/', views.export_po_excel, name='export_po_excel'),
    path('don-dat-hang-nha-cung-cap/export/pdf/<str:ma_don>/', views.export_po_pdf, name='export_po_pdf'),
]
