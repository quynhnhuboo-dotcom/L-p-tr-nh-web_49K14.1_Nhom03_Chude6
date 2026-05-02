from django.urls import path
from . import views

app_name = 'trangchu'

urlpatterns = [
    path('', views.index, name='index'),
    path('dang-nhap/', views.login_view, name='login'),
    path('tong-quan/', views.dashboard, name='dashboard'),
    path('api/tra-cuu-don-hang/', views.tra_cuu_don_hang, name='tra_cuu_don_hang'),
]
