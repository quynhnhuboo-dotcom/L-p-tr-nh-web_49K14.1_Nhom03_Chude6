from django.contrib import admin

from .models import AuditRecord, AuditRecordItem


class AuditRecordItemInline(admin.TabularInline):
    model = AuditRecordItem
    extra = 0


@admin.register(AuditRecord)
class AuditRecordAdmin(admin.ModelAdmin):
    list_display = ("ma_phieu_kiem_ke", "created_by", "created_at", "status")
    list_filter = ("status", "created_at")
    search_fields = ("ma_phieu_kiem_ke", "created_by__username", "created_by__first_name")
    inlines = [AuditRecordItemInline]
