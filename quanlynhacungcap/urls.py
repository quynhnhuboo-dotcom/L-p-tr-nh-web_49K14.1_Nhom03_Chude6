from django.urls import path
from . import views

app_name = 'quanlynhacungcap'

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_ncc, name='add_ncc'),
    path('edit/<int:pk>/', views.edit_ncc, name='edit_ncc'),
    path('delete/<int:pk>/', views.delete_ncc, name='delete_ncc'),
]
