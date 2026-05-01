from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(('trangchu.urls', 'trangchu'), namespace='trangchu')),
    path('accounts/', include(('quanlytaikhoan.urls', 'quanlytaikhoan'), namespace='quanlytaikhoan')),
    path('suppliers/', include(('quanlynhacungcap.urls', 'quanlynhacungcap'), namespace='quanlynhacungcap')),
    path('audit/', include(('quanlykiemke.urls', 'quanlykiemke'), namespace='quanlykiemke')),
    path('delivery/', include(('trangthaigiaohang.urls', 'trangthaigiaohang'), namespace='trangthaigiaohang')),
    path('xuat-nhaphang/', include('xuat_nhaphang.urls')),
    path('products/', include('quanlysanpham.urls')),
    path('reports/', include(('baocao.urls', 'baocao'), namespace='baocao')),
]
