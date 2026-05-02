from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(('trangchu.urls', 'trangchu'), namespace='trangchu')),
    path('tai-khoan/', include(('quanlytaikhoan.urls', 'quanlytaikhoan'), namespace='quanlytaikhoan')),
    path('nha-cung-cap/', include(('quanlynhacungcap.urls', 'quanlynhacungcap'), namespace='quanlynhacungcap')),
    path('kiem-ke/', include(('quanlykiemke.urls', 'quanlykiemke'), namespace='quanlykiemke')),
    path('trang-thai-giao-hang/', include(('trangthaigiaohang.urls', 'trangthaigiaohang'), namespace='trangthaigiaohang')),
    path('xuat-nhaphang/', include('xuat_nhaphang.urls')),
    path('quan-ly-san-pham/', include('quanlysanpham.urls')),
    path('bao-cao/', include(('baocao.urls', 'baocao'), namespace='baocao')),
]
