from django.urls import path
from . import views

app_name = 'quanlysanpham'

urlpatterns = [
    path('', views.danhmucsanpham, name='danhmucsanpham'),
    path('ton-kho/', views.tonkho, name='tonkho'),
    path('canh-bao-han-su-dung/', views.canhbaohansudung, name='canhbaohansudung'),
    path('canh-bao-han-su-dung/settings/', views.caidatcanhbao, name='caidatcanhbao'),
    path('quan-ly-mau-sac/', views.quanlymausac, name='quanlymausac'),
    path('quan-ly-mau-sac/add/', views.add_color, name='add_color'),
    path('quan-ly-mau-sac/get/<int:color_id>/', views.get_color_details, name='get_color_details'),
    path('quan-ly-mau-sac/update/<int:color_id>/', views.update_color, name='update_color'),
    path('add-line/', views.add_line, name='add_line'),
    path('add-product/', views.add_product, name='add_product'),
    path('delete/<int:product_id>/', views.delete_product, name='delete_product'),
    path('delete-line/<int:line_id>/', views.delete_line, name='delete_line'),
]
