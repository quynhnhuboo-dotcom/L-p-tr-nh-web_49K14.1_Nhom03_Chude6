from django.urls import path
from . import views

app_name = 'quanlykiemke'

urlpatterns = [
    path('', views.index, name='index'),
    path('create/', views.create_audit, name='create'),
    path('view/<str:audit_id>/', views.view_audit, name='view'),
    path('edit/<str:audit_id>/', views.edit_audit, name='edit'),
]
