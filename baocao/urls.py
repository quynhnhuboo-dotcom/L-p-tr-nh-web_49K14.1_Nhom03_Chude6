from django.urls import path
from . import views

app_name = 'baocao'

urlpatterns = [
    path('nhap-kho/', views.baocao_nhapkho, name='nhapkho'),
    path('xuat-kho/', views.baocao_xuatkho, name='xuatkho'),
    path('doanh-thu/', views.baocao_doanhthu, name='doanhthu'),
]
