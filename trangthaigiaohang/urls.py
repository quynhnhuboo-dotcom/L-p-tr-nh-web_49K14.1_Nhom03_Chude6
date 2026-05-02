from django.urls import path
from . import views

app_name = 'trangthaigiaohang'

urlpatterns = [
    path('', views.index, name='index'),
    path('view/<str:delivery_id>/', views.view_delivery, name='view'),
    path('tao-don-giao-hang/', views.tao_don_giao_hang, name='tao_don_giao_hang'),
    path('update-status/', views.update_delivery_status, name='update_status'),
    path('api/don-giao-hang/<str:ma_phieu_giao>/', views.api_get_don_giao_hang, name='api_get_don_giao_hang'),
]
