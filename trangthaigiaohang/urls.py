from django.urls import path
from . import views

app_name = 'trangthaigiaohang'

urlpatterns = [
    path('', views.index, name='index'),
    path('view/<str:delivery_id>/', views.view_delivery, name='view'),
]
