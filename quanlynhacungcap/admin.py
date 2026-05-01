from django.contrib import admin
from .models import NhaCungCap

@admin.register(NhaCungCap)
class NhaCungCapAdmin(admin.ModelAdmin):
    list_display = ('ma_ncc', 'ten_ncc', 'so_dien_thoai', 'email', 'trang_thai')
    search_fields = ('ma_ncc', 'ten_ncc', 'so_dien_thoai', 'email')
