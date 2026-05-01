from django.urls import path
from . import views

app_name = 'quanlytaikhoan'

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_account, name='add_account'),
    path('edit/<int:pk>/', views.edit_account, name='edit_account'),
    path('delete/<int:pk>/', views.delete_account, name='delete_account'),
]
