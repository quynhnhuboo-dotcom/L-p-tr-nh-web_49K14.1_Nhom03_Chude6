from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import AuditRecord, AuditRecordItem
from xuat_nhaphang.models import SanPham


@login_required
def index(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    audits_qs = AuditRecord.objects.select_related("created_by").order_by("-created_at", "-id")

    if query:
        audits_qs = audits_qs.filter(ma_phieu_kiem_ke__icontains=query)
    if status:
        audits_qs = audits_qs.filter(status=status)

    paginator = Paginator(audits_qs, 5)
    page_number = request.GET.get("page")
    audits = paginator.get_page(page_number)

    return render(
        request,
        "quanlykiemke/index.html",
        {
            "audits": audits,
            "search_values": {
                "q": query,
                "status": status,
            },
        },
    )


@login_required
def create_audit(request):
    draft_audit = AuditRecord.objects.filter(status=AuditRecord.STATUS_DRAFT).first()
    if draft_audit:
        messages.warning(request, "Hệ thống chỉ cho phép tồn tại 1 phiếu kiểm kê lưu tạm. Vui lòng hoàn thành phiếu này trước khi tạo phiếu mới.")
        return redirect("quanlykiemke:edit", audit_id=draft_audit.ma_phieu_kiem_ke)

    products = SanPham.objects.order_by("ma_san_pham")
    if request.method == "POST":
        status = request.POST.get("status", AuditRecord.STATUS_DRAFT)
        if status not in {AuditRecord.STATUS_DRAFT, AuditRecord.STATUS_COMPLETED}:
            status = AuditRecord.STATUS_DRAFT

        with transaction.atomic():
            audit = AuditRecord.objects.create(
                created_by=request.user,
                status=status,
                note=request.POST.get("note", "").strip(),
            )
            for product in products:
                actual_raw = request.POST.get(f"actual_{product.id}", str(product.so_luong_ton)).strip()
                reason = request.POST.get(f"reason_{product.id}", "").strip()
                try:
                    actual_qty = int(actual_raw)
                except ValueError:
                    actual_qty = product.so_luong_ton

                AuditRecordItem.objects.create(
                    audit_record=audit,
                    san_pham=product,
                    ton_kho=product.so_luong_ton,
                    so_luong_thuc_te=actual_qty,
                    ly_do=reason,
                )

                if status == AuditRecord.STATUS_COMPLETED:
                    product.so_luong_ton = actual_qty
                    product.save(update_fields=['so_luong_ton'])

        messages.success(request, f"Đã tạo phiếu kiểm kê {audit.ma_phieu_kiem_ke}.")
        if audit.status == AuditRecord.STATUS_COMPLETED:
            return redirect("quanlykiemke:view", audit_id=audit.ma_phieu_kiem_ke)
        return redirect("quanlykiemke:edit", audit_id=audit.ma_phieu_kiem_ke)

    return render(
        request,
        "quanlykiemke/create_audit.html",
        {
            "next_audit_code": AuditRecord.generate_next_code(),
            "current_time": timezone.localtime(),
            "created_by_name": request.user.get_full_name() or request.user.username,
            "products": products,
        },
    )


@login_required
def view_audit(request, audit_id):
    audit = get_object_or_404(
        AuditRecord.objects.select_related("created_by").prefetch_related("items__san_pham"),
        ma_phieu_kiem_ke=audit_id,
    )
    items = list(audit.items.all())
    items.sort(key=lambda x: (0 if x.so_luong_thuc_te != x.ton_kho else 1, x.san_pham.ma_san_pham))
    audit.sorted_items = items
    return render(request, "quanlykiemke/view_audit.html", {"audit": audit})


@login_required
def edit_audit(request, audit_id):
    audit = get_object_or_404(
        AuditRecord.objects.select_related("created_by").prefetch_related("items__san_pham"),
        ma_phieu_kiem_ke=audit_id,
    )

    if audit.status == AuditRecord.STATUS_COMPLETED:
        messages.error(request, "Phiếu kiểm kê đã hoàn thành, không thể chỉnh sửa.")
        return redirect("quanlykiemke:view", audit_id=audit.ma_phieu_kiem_ke)

    if request.method == "POST":
        status = request.POST.get("status", audit.status)
        if status not in {AuditRecord.STATUS_DRAFT, AuditRecord.STATUS_COMPLETED}:
            status = audit.status

        with transaction.atomic():
            audit.status = status
            audit.note = request.POST.get("note", audit.note).strip()
            audit.save(update_fields=["status", "note", "updated_at"])

            for item in audit.items.all():
                actual_raw = request.POST.get(f"actual_{item.id}", str(item.so_luong_thuc_te)).strip()
                reason = request.POST.get(f"reason_{item.id}", item.ly_do).strip()
                try:
                    actual_qty = int(actual_raw)
                except ValueError:
                    actual_qty = item.so_luong_thuc_te

                item.so_luong_thuc_te = actual_qty
                item.ly_do = reason
                item.save(update_fields=["so_luong_thuc_te", "ly_do"])

                if status == AuditRecord.STATUS_COMPLETED:
                    item.san_pham.so_luong_ton = actual_qty
                    item.san_pham.save(update_fields=['so_luong_ton'])

        messages.success(request, f"Đã cập nhật phiếu kiểm kê {audit.ma_phieu_kiem_ke}.")
        if audit.status == AuditRecord.STATUS_COMPLETED:
            return redirect("quanlykiemke:view", audit_id=audit.ma_phieu_kiem_ke)
        return redirect("quanlykiemke:edit", audit_id=audit.ma_phieu_kiem_ke)

    items = list(audit.items.all())
    items.sort(key=lambda x: (0 if x.so_luong_thuc_te != x.ton_kho else 1, x.san_pham.ma_san_pham))
    audit.sorted_items = items

    return render(request, "quanlykiemke/edit_audit.html", {"audit": audit})
