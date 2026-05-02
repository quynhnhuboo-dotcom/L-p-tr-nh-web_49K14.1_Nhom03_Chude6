from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .models import PurchaseOrder, PurchaseOrderItem, GoodsReceipt, GoodsReceiptItem, GoodsIssue, GoodsIssueItem, SanPham, NhaCungCap, CustomerOrder, CustomerOrderItem, MauSon, DonViTinh, DungTich, LoaiSon
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.http import HttpResponse, JsonResponse
import openpyxl
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import io
import os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from xuat_nhaphang.models import DongSanPham
from trangchu.models import ActivityLog

def phieu_xuat_kho(request):
    if request.method == 'POST':
        try:
            with transaction.atomic():
                khach_hang = request.POST.get('khach_hang')
                so_dien_thoai = request.POST.get('so_dien_thoai')
                dia_chi = request.POST.get('dia_chi')
                ly_do_xuat = request.POST.get('ly_do_xuat')
                ghi_chu = request.POST.get('ghi_chu')
                ma_don_tham_chieu = request.POST.get('ma_don_tham_chieu')
                
                gi = GoodsIssue.objects.create(
                    ma_don_hang_tham_chieu=ma_don_tham_chieu,
                    khach_hang_id=khach_hang,
                    so_dien_thoai=so_dien_thoai,
                    dia_chi=dia_chi,
                    ly_do_xuat=ly_do_xuat,
                    ghi_chu=ghi_chu
                )
                
                san_pham_ids = request.POST.getlist('san_pham_id[]')
                ma_maus = request.POST.getlist('ma_mau[]')
                so_luongs = request.POST.getlist('so_luong[]')
                don_gias = request.POST.getlist('don_gia[]')
                chiet_khaus = request.POST.getlist('chiet_khau[]')
                
                valid_items = [sid for sid in san_pham_ids if sid]
                if not valid_items:
                    messages.error(request, "Vui lòng thêm ít nhất 1 sản phẩm vào phiếu xuất!")
                    return redirect('xuat_nhaphang:tao_phieu_xuat_moi')
                
                for i in range(len(san_pham_ids)):
                    if san_pham_ids[i]:
                        GoodsIssueItem.objects.create(
                            goods_issue=gi,
                            san_pham_id=san_pham_ids[i],
                            ma_mau=ma_maus[i],
                            so_luong_xuat=int(so_luongs[i] or 1),
                            don_gia=Decimal(don_gias[i] or '0'),
                            chiet_khau=Decimal(chiet_khaus[i] or '0')
                        )
                
                # Update Order Status if linked
                if ma_don_tham_chieu:
                    order = CustomerOrder.objects.filter(ma_don=ma_don_tham_chieu).first()
                    if order:
                        shipped = order.get_shipped_quantity()
                        total = order.get_total_quantity()
                        if shipped >= total:
                            order.trang_thai = 'DA_XUAT'
                        elif shipped > 0:
                            order.trang_thai = 'DA_XUAT_1_PHAN'
                        order.save()

                ActivityLog.objects.create(
                    loai='XUAT_KHO',
                    mo_ta=f"Xuất kho thành công phiếu {gi.ma_phieu_xuat}",
                    chi_tiet=f"Khách hàng: {gi.khach_hang_id}. Lý do: {gi.get_ly_do_xuat_display()}",
                    doi_tuong_lien_quan=gi.ma_phieu_xuat,
                    nguoi_thuc_hien=request.user.get_full_name() or request.user.username
                )

                messages.success(request, f"Đã lập phiếu xuất {gi.ma_phieu_xuat} thành công!")
        except ValueError as ve:
            messages.error(request, f"Lỗi tồn kho: {str(ve)}")
        except Exception as e:
            messages.error(request, f"Lỗi khi lập phiếu xuất: {str(e)}")
        return redirect('xuat_nhaphang:phieu_xuat_kho')

    q = request.GET.get('q', '')
    reason = request.GET.get('reason', '')
    
    from django.db.models import Case, When, Value, IntegerField
    items = GoodsIssue.objects.all().annotate(
        delivery_priority=Case(
            When(don_giao_hang__isnull=True, then=Value(1)),
            default=Value(2),
            output_field=IntegerField(),
        )
    ).order_by('delivery_priority', '-ngay_xuat')
    
    from django.db.models import Q
    if q:
        items = items.filter(Q(ma_phieu_xuat__icontains=q) | Q(khach_hang_id__icontains=q))
    if reason:
        items = items.filter(ly_do_xuat=reason)
        
    from django.core.paginator import Paginator
    paginator = Paginator(items, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    san_phams = SanPham.objects.all()
    mau_sons = MauSon.objects.all()
    return render(request, 'xuat_nhaphang/phieu_xuat_kho.html', {
        'items': page_obj.object_list,
        'page_obj': page_obj,
        'san_phams': san_phams,
        'mau_sons': mau_sons,
        'search_params': {
            'q': q,
            'reason': reason
        }
    })

def don_dat_hang_khach_hang(request):
    if request.method == 'POST':
        try:
            with transaction.atomic():
                ten_khach_hang = request.POST.get('ten_khach_hang')
                so_dien_thoai = request.POST.get('so_dien_thoai')
                dia_chi = request.POST.get('dia_chi')
                ghi_chu = request.POST.get('ghi_chu')
                
                order = CustomerOrder.objects.create(
                    ten_khach_hang=ten_khach_hang,
                    so_dien_thoai=so_dien_thoai,
                    dia_chi=dia_chi,
                    ghi_chu=ghi_chu
                )
                
                san_pham_ids = request.POST.getlist('san_pham_id[]')
                so_luongs = request.POST.getlist('so_luong[]')
                don_gias = request.POST.getlist('don_gia[]')
                
                for i in range(len(san_pham_ids)):
                    if san_pham_ids[i]:
                        CustomerOrderItem.objects.create(
                            customer_order=order,
                            san_pham_id=san_pham_ids[i],
                            so_luong=int(so_luongs[i] or 1),
                            don_gia=Decimal(don_gias[i] or '0')
                        )
                
                ActivityLog.objects.create(
                    loai='DON_HANG',
                    mo_ta=f"Đơn hàng mới {order.ma_don}",
                    chi_tiet=f"Khách hàng: {order.ten_khach_hang}. Tổng giá trị: {order.get_total_value()} đ",
                    doi_tuong_lien_quan=order.ma_don,
                    nguoi_thuc_hien=request.user.get_full_name() or request.user.username
                )
                
                messages.success(request, f"Đã tạo đơn hàng {order.ma_don} thành công!")
        except Exception as e:
            messages.error(request, f"Lỗi khi tạo đơn hàng: {str(e)}")
        return redirect('xuat_nhaphang:don_dat_hang_khach_hang')

    q = request.GET.get('q', '')
    status = request.GET.get('status', '')

    from django.db.models import Case, When, Value, IntegerField
    items = CustomerOrder.objects.all().annotate(
        priority=Case(
            When(trang_thai='CHO_XU_LY', then=Value(1)),
            When(trang_thai='DA_XUAT_1_PHAN', then=Value(2)),
            default=Value(3),
            output_field=IntegerField(),
        )
    ).order_by('priority', '-ngay_dat')

    from django.db.models import Q
    if q:
        items = items.filter(Q(ma_don__icontains=q) | Q(ten_khach_hang__icontains=q) | Q(so_dien_thoai__icontains=q))
    if status:
        items = items.filter(trang_thai=status)

    from django.core.paginator import Paginator
    paginator = Paginator(items, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    san_phams = SanPham.objects.all()
    mau_sons = MauSon.objects.all()
    return render(request, 'xuat_nhaphang/don_dat_hang_khach_hang.html', {
        'items': page_obj.object_list,
        'page_obj': page_obj,
        'san_phams': san_phams,
        'mau_sons': mau_sons,
        'today': timezone.now(),
        'search_params': {
            'q': q,
            'status': status
        }
    })

def edit_order(request, ma_don):
    order = get_object_or_404(CustomerOrder, ma_don=ma_don)
    dong_san_phams = DongSanPham.objects.all()
    san_phams = SanPham.objects.all().select_related('dong_san_pham', 'mau_son', 'dung_tich', 'don_vi_tinh')
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                order.ten_khach_hang = request.POST.get('ten_khach_hang')
                order.so_dien_thoai = request.POST.get('so_dien_thoai')
                order.dia_chi = request.POST.get('dia_chi')
                order.ghi_chu = request.POST.get('ghi_chu')
                
                # Check for ma_phieu updates if it is a completed order
                # Not fully implemented here since ma_phieu is for goods issue
                order.save()
                
                # Update items
                order.items.all().delete()
                san_pham_ids = request.POST.getlist('san_pham_id[]')
                so_luongs = request.POST.getlist('so_luong[]')
                don_gias = request.POST.getlist('don_gia[]')
                
                for i in range(len(san_pham_ids)):
                    if san_pham_ids[i]:
                        CustomerOrderItem.objects.create(
                            customer_order=order,
                            san_pham_id=san_pham_ids[i],
                            so_luong=int(so_luongs[i] or 1),
                            don_gia=Decimal(don_gias[i] or '0')
                        )
                messages.success(request, f"Đã cập nhật đơn hàng {order.ma_don} thành công!")
                return redirect('xuat_nhaphang:edit_order', ma_don=order.ma_don)
        except Exception as e:
            messages.error(request, f"Lỗi khi cập nhật đơn hàng: {str(e)}")
        
    return render(request, 'xuat_nhaphang/chi_tiet_don_hang.html', {
        'order': order,
        'dong_san_phams': dong_san_phams,
        'san_phams': san_phams,
        'today': timezone.now()
    })

def tao_don_hang(request):
    dong_san_phams = DongSanPham.objects.all()
    san_phams = SanPham.objects.all().select_related('dong_san_pham', 'mau_son', 'dung_tich', 'don_vi_tinh')
    return render(request, 'xuat_nhaphang/chi_tiet_don_hang.html', {
        'order': None,
        'dong_san_phams': dong_san_phams,
        'san_phams': san_phams,
        'today': timezone.now()
    })

def tao_phieu_xuat_kho(request, ma_don=None):
    order = None
    if ma_don:
        order = get_object_or_404(CustomerOrder, ma_don=ma_don)
    
    dong_san_phams = DongSanPham.objects.all()
    san_phams = SanPham.objects.all().select_related('dong_san_pham', 'mau_son', 'dung_tich', 'don_vi_tinh')
    
    # Pre-process products for JS
    products_json = []
    for sp in san_phams:
        products_json.append({
            'id': sp.id,
            'ma_sp': sp.ma_san_pham,
            'dong_id': sp.dong_san_pham.id if sp.dong_san_pham else None,
            'mau_id': sp.mau_son.id if sp.mau_son else None,
            'mau_ten': sp.mau_son.ten_mau if sp.mau_son else "N/A",
            'mau_ma': sp.mau_son.ma_mau if sp.mau_son else "N/A",
            'dung_tich_id': sp.dung_tich.id if sp.dung_tich else None,
            'dung_tich_ten': sp.dung_tich.ten_dung_tich if sp.dung_tich else "N/A",
            'dvt_id': sp.don_vi_tinh.id if sp.don_vi_tinh else None,
            'dvt_ten': sp.don_vi_tinh.ten_dvt if sp.don_vi_tinh else "N/A",
            'gia': float(sp.gia_ban)
        })

    return render(request, 'xuat_nhaphang/lap_phieu_xuat_kho.html', {
        'order': order,
        'dong_san_phams': dong_san_phams,
        'products_json': products_json,
        'today': timezone.now()
    })

def edit_phieu_xuat_kho(request, ma_phieu):
    gi = get_object_or_404(GoodsIssue, ma_phieu_xuat=ma_phieu)
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                gi.khach_hang_id = request.POST.get('khach_hang')
                gi.so_dien_thoai = request.POST.get('so_dien_thoai')
                gi.dia_chi = request.POST.get('dia_chi')
                gi.ly_do_xuat = request.POST.get('ly_do_xuat')
                gi.ghi_chu = request.POST.get('ghi_chu')
                gi.save()
                
                # Delete old items and restore stock
                for item in gi.items.all():
                    item.san_pham.so_luong_ton += item.so_luong_xuat
                    item.san_pham.save()
                gi.items.all().delete()
                
                # Create new items
                san_pham_ids = request.POST.getlist('san_pham_id[]')
                ma_maus = request.POST.getlist('ma_mau[]')
                so_luongs = request.POST.getlist('so_luong[]')
                don_gias = request.POST.getlist('don_gia[]')
                chiet_khaus = request.POST.getlist('chiet_khau[]')
                
                valid_items = [sid for sid in san_pham_ids if sid]
                if not valid_items:
                    raise ValueError("Phiếu xuất phải có ít nhất 1 sản phẩm!")
                
                for i in range(len(san_pham_ids)):
                    if san_pham_ids[i]:
                        GoodsIssueItem.objects.create(
                            goods_issue=gi,
                            san_pham_id=san_pham_ids[i],
                            ma_mau=ma_maus[i] if i < len(ma_maus) else 'N/A',
                            so_luong_xuat=int(so_luongs[i] or 1),
                            don_gia=Decimal(don_gias[i] or '0'),
                            chiet_khau=Decimal(chiet_khaus[i] or '0') if i < len(chiet_khaus) else 0
                        )
                messages.success(request, f"Đã cập nhật phiếu xuất {gi.ma_phieu_xuat} thành công!")
                return redirect('xuat_nhaphang:phieu_xuat_kho')
        except Exception as e:
            messages.error(request, f"Lỗi khi cập nhật phiếu xuất: {str(e)}")
            
    dong_san_phams = DongSanPham.objects.all()
    san_phams = SanPham.objects.all().select_related('dong_san_pham', 'mau_son', 'dung_tich', 'don_vi_tinh')
    
    products_json = []
    for sp in san_phams:
        products_json.append({
            'id': sp.id,
            'ma_sp': sp.ma_san_pham,
            'dong_id': sp.dong_san_pham.id if sp.dong_san_pham else None,
            'mau_id': sp.mau_son.id if sp.mau_son else None,
            'mau_ten': sp.mau_son.ten_mau if sp.mau_son else "N/A",
            'mau_ma': sp.mau_son.ma_mau if sp.mau_son else "N/A",
            'dung_tich_id': sp.dung_tich.id if sp.dung_tich else None,
            'dung_tich_ten': sp.dung_tich.ten_dung_tich if sp.dung_tich else "N/A",
            'dvt_id': sp.don_vi_tinh.id if sp.don_vi_tinh else None,
            'dvt_ten': sp.don_vi_tinh.ten_dvt if sp.don_vi_tinh else "N/A",
            'gia': float(sp.gia_ban)
        })

    return render(request, 'xuat_nhaphang/edit_phieu_xuat_kho.html', {
        'gi': gi,
        'dong_san_phams': dong_san_phams,
        'products_json': products_json,
        'today': timezone.now()
    })

from django.db.models import Sum, F, ExpressionWrapper, DecimalField, Q

def phieu_nhap_kho(request):
    # Filtering
    q = request.GET.get('q', '')
    ncc_id = request.GET.get('ncc', '')
    status = request.GET.get('status', '')
    from_date = request.GET.get('from_date', '')
    to_date = request.GET.get('to_date', '')

    items = GoodsReceipt.objects.all().annotate(
        total_qty=Sum('items__so_luong_thuc_nhan'),
        total_value=Sum(
            ExpressionWrapper(
                F('items__so_luong_thuc_nhan') * F('items__don_gia') * (1 - F('items__chiet_khau') / 100.0),
                output_field=DecimalField()
            )
        )
    ).order_by('-ngay_nhap')

    if q:
        items = items.filter(ma_phieu_nhap__icontains=q)
    if ncc_id:
        items = items.filter(Q(nha_cung_cap_id=ncc_id) | Q(ma_don_hang_tham_chieu__nha_cung_cap_id=ncc_id))
    if status:
        items = items.filter(trang_thai=status)
    if from_date:
        items = items.filter(ngay_nhap__date__gte=from_date)
    if to_date:
        items = items.filter(ngay_nhap__date__lte=to_date)

    pos = PurchaseOrder.objects.filter(trang_thai='CHO_GIAO')
    nccs = NhaCungCap.objects.all()
    san_phams = SanPham.objects.all()
    
    return render(request, 'xuat_nhaphang/phieu_nhap_kho.html', {
        'items': items,
        'pos': pos,
        'nccs': nccs,
        'san_phams': san_phams,
        'search_params': {
            'q': q,
            'ncc': ncc_id,
            'status': status,
            'from_date': from_date,
            'to_date': to_date
        }
    })

def tao_phieu_nhap(request):
    if request.method == 'POST':
        try:
            with transaction.atomic():
                po_id = request.POST.get('po_id')
                nha_cung_cap_id = request.POST.get('nha_cung_cap_id')
                trang_thai = request.POST.get('trang_thai', 'DA_NHAP_KHO')
                ghi_chu = request.POST.get('ghi_chu')
                thue_vat = request.POST.get('thue_vat', 10)
                chung_tu_file = request.FILES.get('chung_tu_file')
                
                gr = GoodsReceipt.objects.create(
                    ma_don_hang_tham_chieu_id=po_id if po_id else None,
                    nha_cung_cap_id=nha_cung_cap_id if nha_cung_cap_id else None,
                    nguoi_lap_phieu=request.user,
                    trang_thai=trang_thai,
                    thue_vat=thue_vat,
                    chung_tu_file=chung_tu_file,
                    ghi_chu=ghi_chu
                )
                
                san_pham_ids = request.POST.getlist('san_pham_id[]')
                ma_maus = request.POST.getlist('ma_mau[]')
                ma_los = request.POST.getlist('ma_lo[]')
                ngay_sxs = request.POST.getlist('ngay_sx[]')
                han_sds = request.POST.getlist('han_sd[]')
                so_luong_thucs = request.POST.getlist('so_luong[]') # Update to match new UI
                don_gias = request.POST.getlist('don_gia[]')
                chiet_khaus = request.POST.getlist('chiet_khau[]')
                
                for i in range(len(san_pham_ids)):
                    if san_pham_ids[i]:
                        # Nếu trạng thái là DA_NHAP_KHO, tín hiệu post_save của GoodsReceiptItem sẽ tự động cộng tồn kho và tính lại giá nhập trung bình.
                        GoodsReceiptItem.objects.create(
                            goods_receipt=gr,
                            san_pham_id=san_pham_ids[i],
                            ma_mau=ma_maus[i] if i < len(ma_maus) else '',
                            ma_lo_san_xuat=ma_los[i] if i < len(ma_los) else 'LOT-DEFAULT',
                            ngay_san_xuat=ngay_sxs[i] if i < len(ngay_sxs) and ngay_sxs[i] else None,
                            han_su_dung=han_sds[i] if i < len(han_sds) and han_sds[i] else timezone.now().date(),
                            so_luong_thuc_nhan=int(so_luong_thucs[i] or 1),
                            don_gia=Decimal(don_gias[i] or '0'),
                            chiet_khau=Decimal(chiet_khaus[i] or '0') if i < len(chiet_khaus) else 0,
                            tinh_trang_bao_bi='BINH_THUONG'
                        )
                
                if po_id and trang_thai == 'DA_NHAP_KHO':
                    po = PurchaseOrder.objects.get(id=po_id)
                    po.trang_thai = 'DA_NHAN'
                    po.trang_thai = 'DA_NHAN'
                    po.save()

                ActivityLog.objects.create(
                    loai='NHAP_KHO',
                    mo_ta=f"Nhập kho thành công phiếu {gr.ma_phieu_nhap}",
                    chi_tiet=f"Tham chiếu đơn: {gr.ma_don_hang_tham_chieu.ma_don_hang if gr.ma_don_hang_tham_chieu else 'Trực tiếp'}",
                    doi_tuong_lien_quan=gr.ma_phieu_nhap,
                    nguoi_thuc_hien=request.user.get_full_name() or request.user.username
                )

                messages.success(request, f"Đã lập phiếu nhập {gr.ma_phieu_nhap} thành công!")
        except Exception as e:
            messages.error(request, f"Lỗi khi lập phiếu nhập: {str(e)}")
        return redirect('xuat_nhaphang:phieu_nhap_kho')

    nccs = NhaCungCap.objects.all()
    dong_san_phams = DongSanPham.objects.all()
    san_phams = SanPham.objects.all().select_related('dong_san_pham', 'mau_son', 'dung_tich', 'don_vi_tinh')
    
    products_json = []
    for sp in san_phams:
        products_json.append({
            'id': sp.id,
            'ma_sp': sp.ma_san_pham,
            'dong_id': sp.dong_san_pham.id if sp.dong_san_pham else None,
            'mau_id': sp.mau_son.id if sp.mau_son else None,
            'mau_ten': sp.mau_son.ten_mau if sp.mau_son else "N/A",
            'mau_ma': sp.mau_son.ma_mau if sp.mau_son else "N/A",
            'dung_tich_id': sp.dung_tich.id if sp.dung_tich else None,
            'dung_tich_ten': sp.dung_tich.ten_dung_tich if sp.dung_tich else "N/A",
            'dvt_id': sp.don_vi_tinh.id if sp.don_vi_tinh else None,
            'dvt_ten': sp.don_vi_tinh.ten_dvt if sp.don_vi_tinh else "N/A",
            'gia': float(sp.don_gia_nhap)
        })

    return render(request, 'xuat_nhaphang/tao_phieu_nhap.html', {
        'nccs': nccs,
        'dong_san_phams': dong_san_phams,
        'products_json': products_json,
        'today': timezone.now()
    })

def edit_phieu_nhap_kho(request, ma_phieu):
    gr = get_object_or_404(GoodsReceipt, ma_phieu_nhap=ma_phieu)
    old_status = gr.trang_thai
    
    if request.method == 'POST':
        if old_status in ['DA_NHAP_KHO', 'DA_HUY']:
            if old_status == 'DA_NHAP_KHO':
                gr.ghi_chu = request.POST.get('ghi_chu')
                gr.save(update_fields=['ghi_chu'])
                messages.success(request, f"Đã cập nhật ghi chú cho phiếu nhập {gr.ma_phieu_nhap}!")
            else:
                messages.error(request, "Không thể chỉnh sửa phiếu đã hủy.")
            return redirect('xuat_nhaphang:edit_phieu_nhap_kho', ma_phieu=gr.ma_phieu_nhap)

        try:
            with transaction.atomic():
                gr.nha_cung_cap_id = request.POST.get('nha_cung_cap_id')
                gr.po_id = request.POST.get('po_id') or None
                gr.thue_vat = request.POST.get('thue_vat', 10)
                gr.ghi_chu = request.POST.get('ghi_chu')
                gr.trang_thai = request.POST.get('trang_thai', 'BAN_NHAP')
                if request.FILES.get('chung_tu_file'):
                    gr.chung_tu_file = request.FILES.get('chung_tu_file')
                gr.save()
                
                # Hoàn tác số lượng tồn kho nếu phiếu cũ đã ở trạng thái ĐÃ NHẬP KHO
                if old_status == 'DA_NHAP_KHO':
                    for item in gr.items.all():
                        sp = item.san_pham
                        sp.so_luong_ton -= item.so_luong_thuc_nhan
                        sp.save()
                
                gr.items.all().delete()
                
                san_pham_ids = request.POST.getlist('san_pham_id[]')
                ma_maus = request.POST.getlist('ma_mau[]')
                ma_los = request.POST.getlist('ma_lo[]')
                ngay_sxs = request.POST.getlist('ngay_sx[]')
                han_sds = request.POST.getlist('han_sd[]')
                so_luong_thucs = request.POST.getlist('so_luong[]')
                don_gias = request.POST.getlist('don_gia[]')
                chiet_khaus = request.POST.getlist('chiet_khau[]')
                
                for i in range(len(san_pham_ids)):
                    if san_pham_ids[i]:
                        GoodsReceiptItem.objects.create(
                            goods_receipt=gr,
                            san_pham_id=san_pham_ids[i],
                            ma_mau=ma_maus[i] if i < len(ma_maus) else '',
                            ma_lo_san_xuat=ma_los[i] if i < len(ma_los) else 'LOT-DEFAULT',
                            ngay_san_xuat=ngay_sxs[i] if i < len(ngay_sxs) and ngay_sxs[i] else None,
                            han_su_dung=han_sds[i] if i < len(han_sds) and han_sds[i] else timezone.now().date(),
                            so_luong_thuc_nhan=int(so_luong_thucs[i] or 1),
                            don_gia=Decimal(don_gias[i] or '0'),
                            chiet_khau=Decimal(chiet_khaus[i] or '0') if i < len(chiet_khaus) else 0,
                            tinh_trang_bao_bi='BINH_THUONG'
                        )
                messages.success(request, f"Đã cập nhật phiếu nhập {gr.ma_phieu_nhap} thành công!")
                return redirect('xuat_nhaphang:phieu_nhap_kho')
        except Exception as e:
            messages.error(request, f"Lỗi khi cập nhật phiếu nhập: {str(e)}")

    nccs = NhaCungCap.objects.all()
    dong_san_phams = DongSanPham.objects.all()
    san_phams = SanPham.objects.all().select_related('dong_san_pham', 'mau_son', 'dung_tich', 'don_vi_tinh')
    
    products_json = []
    for sp in san_phams:
        products_json.append({
            'id': sp.id,
            'ma_sp': sp.ma_san_pham,
            'dong_id': sp.dong_san_pham.id if sp.dong_san_pham else None,
            'mau_id': sp.mau_son.id if sp.mau_son else None,
            'mau_ten': sp.mau_son.ten_mau if sp.mau_son else "N/A",
            'mau_ma': sp.mau_son.ma_mau if sp.mau_son else "N/A",
            'dung_tich_id': sp.dung_tich.id if sp.dung_tich else None,
            'dung_tich_ten': sp.dung_tich.ten_dung_tich if sp.dung_tich else "N/A",
            'dvt_id': sp.don_vi_tinh.id if sp.don_vi_tinh else None,
            'dvt_ten': sp.don_vi_tinh.ten_dvt if sp.don_vi_tinh else "N/A",
            'gia': float(sp.don_gia_nhap)
        })

    return render(request, 'xuat_nhaphang/edit_phieu_nhap_kho.html', {
        'gr': gr,
        'nccs': nccs,
        'dong_san_phams': dong_san_phams,
        'products_json': products_json,
        'today': timezone.now()
    })

def export_receipt_pdf(request, ma_phieu):
    gr = get_object_or_404(GoodsReceipt, ma_phieu_nhap=ma_phieu)
    buffer = io.BytesIO()
    
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    
    font_path = "C:\\Windows\\Fonts\\arial.ttf"
    if os.path.exists(font_path):
        try:
            pdfmetrics.registerFont(TTFont('Arial', font_path))
            font_name = 'Arial'
        except Exception:
            font_name = 'Helvetica'
    else:
        font_name = 'Helvetica'

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(name='CustomTitle', fontName=font_name, fontSize=16, alignment=1, spaceAfter=12, textColor=colors.HexColor('#1e293b'))
    normal_style = ParagraphStyle(name='CustomNormal', fontName=font_name, fontSize=11, spaceAfter=6, textColor=colors.HexColor('#334155'))
    
    elements = []
    
    # Tiêu đề
    elements.append(Paragraph(f"PHIẾU NHẬP KHO: {gr.ma_phieu_nhap}", title_style))
    
    # Thông tin chung
    ncc_name = gr.nha_cung_cap.ten_ncc if gr.nha_cung_cap else (gr.ma_don_hang_tham_chieu.nha_cung_cap.ten_ncc if gr.ma_don_hang_tham_chieu else "Không xác định")
    elements.append(Paragraph(f"<b>Nhà cung cấp:</b> {ncc_name}", normal_style))
    elements.append(Paragraph(f"<b>Ngày nhập:</b> {gr.ngay_nhap.strftime('%d/%m/%Y')}", normal_style))
    if gr.ma_don_hang_tham_chieu:
        elements.append(Paragraph(f"<b>Từ Đơn đặt hàng:</b> {gr.ma_don_hang_tham_chieu.ma_don_hang}", normal_style))
    elements.append(Spacer(1, 15))
    
    # Bảng chi tiết
    data = [["STT", "Tên sản phẩm", "Mã màu", "ĐVT", "Số lượng", "Đơn giá", "Thành tiền"]]
    
    total_amount = 0
    for idx, item in enumerate(gr.items.all(), 1):
        sp = item.san_pham
        mau = sp.mau_son
        ma_mau = mau.ma_mau if mau else ""
        dvt = f"{sp.dung_tich.ten_dung_tich} / {sp.don_vi_tinh.ten_dvt}"
        thanh_tien = float(item.so_luong_thuc_nhan * item.don_gia)
        total_amount += thanh_tien
        
        data.append([
            str(idx), 
            Paragraph(sp.ten_san_pham, ParagraphStyle(name='Cell', fontName=font_name, fontSize=9)), 
            ma_mau, 
            dvt, 
            str(item.so_luong_thuc_nhan), 
            f"{float(item.don_gia):,.0f}", 
            f"{thanh_tien:,.0f}"
        ])
        
    data.append(["", "", "", "", "", "TỔNG CỘNG", f"{total_amount:,.0f}"])
        
    # Cấu hình bảng
    t = Table(data, colWidths=[30, 150, 60, 80, 50, 70, 80])
    t.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), font_name),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('ALIGN', (0,1), (0,-1), 'CENTER'),
        ('ALIGN', (2,1), (4,-1), 'CENTER'),
        ('ALIGN', (5,1), (6,-1), 'RIGHT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#345DA7')),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#f1f5f9')),
        ('FONTNAME', (0,-1), (-1,-1), font_name),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#94a3b8')),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    
    elements.append(t)
    doc.build(elements)
    
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="GR_{ma_phieu}.pdf"'
    return response

def don_dat_hang_nha_cung_cap(request):
    q = request.GET.get('q', '')
    ncc_id = request.GET.get('ncc', '')
    status = request.GET.get('status', '')

    items = PurchaseOrder.objects.all().order_by('-ngay_dat')
    
    if q:
        items = items.filter(ma_don_hang__icontains=q)
    if ncc_id:
        items = items.filter(nha_cung_cap_id=ncc_id)
    if status:
        items = items.filter(trang_thai=status)

    nccs = NhaCungCap.objects.all()
    return render(request, 'xuat_nhaphang/don_dat_hang_nha_cung_cap.html', {
        'items': items,
        'nccs': nccs,
        'search_params': {
            'q': q,
            'ncc': ncc_id,
            'status': status
        }
    })

def tao_don_dat_hang_ncc(request):
    if request.method == 'POST':
        try:
            with transaction.atomic():
                nha_cung_cap_id = request.POST.get('nha_cung_cap_id')
                ngay_du_kien_nhan = request.POST.get('ngay_du_kien_nhan')
                ghi_chu = request.POST.get('ghi_chu')
                
                po = PurchaseOrder.objects.create(
                    nha_cung_cap_id=nha_cung_cap_id,
                    ngay_du_kien_nhan=ngay_du_kien_nhan,
                    ghi_chu=ghi_chu
                )
                
                san_pham_ids = request.POST.getlist('san_pham_id[]')
                so_luongs = request.POST.getlist('so_luong[]')
                don_gias = request.POST.getlist('don_gia[]')
                
                has_items = False
                for i in range(len(san_pham_ids)):
                    if san_pham_ids[i]:
                        PurchaseOrderItem.objects.create(
                            purchase_order=po,
                            san_pham_id=san_pham_ids[i],
                            so_luong_dat=int(so_luongs[i] or 1),
                            don_gia=Decimal(don_gias[i] or '0')
                        )
                        has_items = True
                
                if not has_items:
                    raise Exception("Vui lòng chọn ít nhất một sản phẩm hợp lệ.")
                    
                ActivityLog.objects.create(
                    loai='DON_HANG',
                    mo_ta=f"Tạo đơn đặt hàng NCC {po.ma_don_hang}",
                    chi_tiet=f"Nhà cung cấp: {po.nha_cung_cap.ten_ncc}",
                    doi_tuong_lien_quan=po.ma_don_hang,
                    nguoi_thuc_hien=request.user.get_full_name() or request.user.username
                )
                
                messages.success(request, f"Đã tạo đơn hàng {po.ma_don_hang} thành công!")
                return redirect('xuat_nhaphang:edit_don_dat_hang_ncc', ma_don=po.ma_don_hang)
        except Exception as e:
            messages.error(request, f"Lỗi khi tạo đơn hàng: {str(e)}")
            return redirect('xuat_nhaphang:tao_don_dat_hang_ncc')

    nccs = NhaCungCap.objects.all()
    dong_san_phams = DongSanPham.objects.all()
    san_phams = SanPham.objects.all().select_related('dong_san_pham', 'mau_son', 'dung_tich', 'don_vi_tinh')
    
    return render(request, 'xuat_nhaphang/lap_don_dat_hang_nha_cung_cap.html', {
        'nccs': nccs,
        'dong_san_phams': dong_san_phams,
        'san_phams': san_phams,
        'today': timezone.now()
    })

def edit_don_dat_hang_ncc(request, ma_don):
    po = get_object_or_404(PurchaseOrder, ma_don_hang=ma_don)
    
    if request.method == 'POST':
        if po.trang_thai == 'DA_HUY':
            messages.error(request, "Không thể chỉnh sửa đơn hàng đã hủy.")
            return redirect('xuat_nhaphang:edit_don_dat_hang_ncc', ma_don=po.ma_don_hang)
            
        if po.trang_thai == 'DA_NHAN':
            po.ghi_chu = request.POST.get('ghi_chu')
            po.save(update_fields=['ghi_chu'])
            messages.success(request, f"Đã cập nhật ghi chú cho đơn hàng {po.ma_don_hang}!")
            return redirect('xuat_nhaphang:edit_don_dat_hang_ncc', ma_don=po.ma_don_hang)

        try:
            with transaction.atomic():
                po.nha_cung_cap_id = request.POST.get('nha_cung_cap_id')
                po.ngay_du_kien_nhan = request.POST.get('ngay_du_kien_nhan')
                po.trang_thai = request.POST.get('trang_thai', po.trang_thai)
                po.ghi_chu = request.POST.get('ghi_chu')
                po.save()
                
                ActivityLog.objects.create(
                    loai='DON_HANG',
                    mo_ta=f"Cập nhật đơn đặt hàng NCC {po.ma_don_hang}",
                    chi_tiet=f"Trạng thái: {po.get_trang_thai_display()}. Nhà cung cấp: {po.nha_cung_cap.ten_ncc}",
                    doi_tuong_lien_quan=po.ma_don_hang,
                    nguoi_thuc_hien=request.user.get_full_name() or request.user.username
                )
                
                # Update items: delete old and create new for simplicity or update existing
                po.items.all().delete()
                
                san_pham_ids = request.POST.getlist('san_pham_id[]')
                so_luongs = request.POST.getlist('so_luong[]')
                don_gias = request.POST.getlist('don_gia[]')
                
                for i in range(len(san_pham_ids)):
                    if san_pham_ids[i]:
                        PurchaseOrderItem.objects.create(
                            purchase_order=po,
                            san_pham_id=san_pham_ids[i],
                            so_luong_dat=int(so_luongs[i] or 1),
                            don_gia=Decimal(don_gias[i] or '0')
                        )
                messages.success(request, f"Đã cập nhật đơn hàng {po.ma_don_hang} thành công!")
                return redirect('xuat_nhaphang:edit_don_dat_hang_ncc', ma_don=po.ma_don_hang)
        except Exception as e:
            messages.error(request, f"Lỗi khi cập nhật đơn hàng: {str(e)}")

    nccs = NhaCungCap.objects.all()
    dong_san_phams = DongSanPham.objects.all()
    san_phams = SanPham.objects.all().select_related('dong_san_pham', 'mau_son', 'dung_tich', 'don_vi_tinh')
    
    return render(request, 'xuat_nhaphang/lap_don_dat_hang_nha_cung_cap.html', {
        'po': po,
        'nccs': nccs,
        'dong_san_phams': dong_san_phams,
        'san_phams': san_phams,
        'today': timezone.now()
    })

def export_po_excel(request, ma_don):
    po = get_object_or_404(PurchaseOrder, ma_don_hang=ma_don)
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Don Dat Hang"
    
    ws.append(["MÃ ĐƠN HÀNG", po.ma_don_hang])
    ws.append(["NHÀ CUNG CẤP", po.nha_cung_cap.ten_ncc])
    ws.append(["NGÀY ĐẶT", po.ngay_dat.strftime("%d/%m/%Y")])
    ws.append([])
    ws.append(["STT", "Tên sản phẩm", "Mã màu", "Tên màu", "ĐVT / Quy cách", "Số lượng", "Đơn giá", "Thành tiền"])
    
    for idx, item in enumerate(po.items.all(), 1):
        sp = item.san_pham
        mau = sp.mau_son
        ws.append([
            idx,
            sp.ten_san_pham,
            mau.ma_mau if mau else "",
            mau.ten_mau if mau else "",
            f"{sp.dung_tich.ten_dung_tich} / {sp.don_vi_tinh.ten_dvt}",
            item.so_luong_dat,
            float(item.don_gia),
            float(item.thanh_tien)
        ])
    
    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = f"attachment; filename=PO_{ma_don}.xlsx"
    wb.save(response)
    return response

def export_po_pdf(request, ma_don):
    po = get_object_or_404(PurchaseOrder, ma_don_hang=ma_don)
    buffer = io.BytesIO()
    
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    
    font_path = "C:\\Windows\\Fonts\\arial.ttf"
    if os.path.exists(font_path):
        try:
            pdfmetrics.registerFont(TTFont('Arial', font_path))
            font_name = 'Arial'
        except Exception:
            font_name = 'Helvetica'
    else:
        font_name = 'Helvetica'

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(name='CustomTitle', fontName=font_name, fontSize=16, alignment=1, spaceAfter=12, textColor=colors.HexColor('#1e293b'))
    normal_style = ParagraphStyle(name='CustomNormal', fontName=font_name, fontSize=11, spaceAfter=6, textColor=colors.HexColor('#334155'))
    
    elements = []
    
    elements.append(Paragraph(f"ĐƠN ĐẶT HÀNG NCC: {po.ma_don_hang}", title_style))
    elements.append(Paragraph(f"<b>Nhà cung cấp:</b> {po.nha_cung_cap.ten_ncc}", normal_style))
    elements.append(Paragraph(f"<b>Ngày đặt:</b> {po.ngay_dat.strftime('%d/%m/%Y')}", normal_style))
    if po.ngay_du_kien_nhan:
        elements.append(Paragraph(f"<b>Dự kiến nhận:</b> {po.ngay_du_kien_nhan.strftime('%d/%m/%Y')}", normal_style))
    elements.append(Spacer(1, 15))
    
    data = [["STT", "Tên sản phẩm", "Mã màu", "ĐVT", "Số lượng", "Đơn giá", "Thành tiền"]]
    
    total_amount = 0
    for idx, item in enumerate(po.items.all(), 1):
        sp = item.san_pham
        mau = sp.mau_son
        ma_mau = mau.ma_mau if mau else ""
        dvt = f"{sp.dung_tich.ten_dung_tich} / {sp.don_vi_tinh.ten_dvt}"
        thanh_tien = float(item.thanh_tien)
        total_amount += thanh_tien
        
        data.append([
            str(idx), 
            Paragraph(sp.ten_san_pham, ParagraphStyle(name='Cell', fontName=font_name, fontSize=9)), 
            ma_mau, 
            dvt, 
            str(item.so_luong_dat), 
            f"{float(item.don_gia):,.0f}", 
            f"{thanh_tien:,.0f}"
        ])
        
    data.append(["", "", "", "", "", "TỔNG CỘNG", f"{total_amount:,.0f}"])
        
    t = Table(data, colWidths=[30, 150, 60, 80, 50, 70, 80])
    t.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), font_name),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('ALIGN', (0,1), (0,-1), 'CENTER'),
        ('ALIGN', (2,1), (4,-1), 'CENTER'),
        ('ALIGN', (5,1), (6,-1), 'RIGHT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#345DA7')),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#f1f5f9')),
        ('FONTNAME', (0,-1), (-1,-1), font_name),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#94a3b8')),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    
    elements.append(t)
    doc.build(elements)
    
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="PO_{ma_don}.pdf"'
    return response

@require_POST
def delete_order(request, ma_don):
    try:
        order = get_object_or_404(CustomerOrder, ma_don=ma_don)
        order.delete()
        messages.success(request, f"Đã xóa đơn hàng {ma_don} thành công.")
    except Exception as e:
        messages.error(request, f"Lỗi khi xóa đơn hàng: {str(e)}")
    return redirect('xuat_nhaphang:don_dat_hang_khach_hang')

@require_POST
def delete_phieu_xuat(request, ma_phieu):
    messages.error(request, "Không thể xóa phiếu xuất kho đã hoàn tất để tránh sai lệch dữ liệu tồn kho.")
    return redirect('xuat_nhaphang:phieu_xuat_kho')

@require_POST
def delete_phieu_nhap(request, ma_phieu):
    try:
        with transaction.atomic():
            gr = get_object_or_404(GoodsReceipt, ma_phieu_nhap=ma_phieu)
            if gr.trang_thai == 'DA_NHAP_KHO':
                messages.error(request, "Không thể xóa phiếu nhập kho đã hoàn tất.")
                return redirect('xuat_nhaphang:phieu_nhap_kho')
            gr.delete()
            messages.success(request, f"Đã xóa phiếu nhập {ma_phieu} thành công.")
    except Exception as e:
        messages.error(request, f"Lỗi khi xóa phiếu nhập: {str(e)}")
    return redirect('xuat_nhaphang:phieu_nhap_kho')

def api_get_phieu_xuat(request, ma_phieu):
    gi = get_object_or_404(GoodsIssue, ma_phieu_xuat=ma_phieu)
    items = []
    for idx, item in enumerate(gi.items.all(), 1):
        items.append({
            'stt': idx,
            'ten_hang_hoa': item.san_pham.ten_san_pham,
            'ma_hang': item.san_pham.ma_san_pham,
            'dvt': item.san_pham.don_vi_tinh.ten_dvt if item.san_pham.don_vi_tinh else '',
            'don_gia': float(item.don_gia),
            'so_luong': item.so_luong_xuat,
            'thanh_tien': float(item.don_gia) * item.so_luong_xuat * (1 - float(item.chiet_khau)/100)
        })
    data = {
        'ma_phieu_xuat': gi.ma_phieu_xuat,
        'nguon_nhan': gi.khach_hang_id,
        'ma_don': gi.ma_don_hang_tham_chieu or '',
        'so_dien_thoai': gi.so_dien_thoai or '',
        'dia_chi': gi.dia_chi or '',
        'ghi_chu': gi.ghi_chu or '',
        'ngay_dat_hang': gi.ngay_xuat.strftime('%Y-%m-%dT%H:%M') if gi.ngay_xuat else '',
        'items': items
    }
    return JsonResponse(data)

