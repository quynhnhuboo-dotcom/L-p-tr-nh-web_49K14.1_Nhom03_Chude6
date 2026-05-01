from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from quanlykiemke.models import AuditRecordItem

@receiver(post_save, sender=AuditRecordItem)
def update_stock_on_audit(sender, instance, created, **kwargs):
    """
    Update SanPham stock when an AuditRecordItem is saved.
    This ensures 'ton_kho' in SanPham matches 'so_luong_thuc_te' after audit.
    """
    if instance.audit_record.status == "HOAN_THANH":
        product = instance.san_pham
        product.so_luong_ton = instance.so_luong_thuc_te
        product.save()
