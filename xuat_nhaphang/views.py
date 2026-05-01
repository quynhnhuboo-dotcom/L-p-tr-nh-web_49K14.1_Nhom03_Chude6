from django.shortcuts import render, redirect, get_object_or_404
from .models import PurchaseOrder, PurchaseOrderItem, GoodsReceipt, GoodsReceiptItem, GoodsIssue, GoodsIssueItem, SanPham, NhaCungCap, CustomerOrder, CustomerOrderItem, MauSon, DonViTinh, DungTich, LoaiSon
from django.contrib import messages
from django.db import transaction
from django.utils import timezone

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
                
                for i in range(len(san_pham_ids)):
                    if san_pham_ids[i]:
                        GoodsIssueItem.objects.create(
                            goods_issue=gi,
                            san_pham_id=san_pham_ids[i],
                            ma_mau=ma_maus[i],
                            so_luong_xuat=so_luongs[i],
                            don_gia=don_gias[i],
                            chiet_khau=chiet_khaus[i]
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

                messages.success(request, f"Đã lập phiếu xuất {gi.ma_phieu_xuat} thành công!")
        except ValueError as ve:
            messages.error(request, f"Lỗi tồn kho: {str(ve)}")
        except Exception as e:
            messages.error(request, f"Lỗi khi lập phiếu xuất: {str(e)}")
        return redirect('xuat_nhaphang:phieu_xuat_kho')

    items = GoodsIssue.objects.all().order_by('-ngay_xuat')
    san_phams = SanPham.objects.all()
    mau_sons = MauSon.objects.all()
    return render(request, 'xuat_nhaphang/phieu_xuat_kho.html', {
        'items': items,
        'san_phams': san_phams,
        'mau_sons': mau_sons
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
                            so_luong=so_luongs[i],
                            don_gia=don_gias[i]
                        )
                messages.success(request, f"Đã tạo đơn hàng {order.ma_don} thành công!")
        except Exception as e:
            messages.error(request, f"Lỗi khi tạo đơn hàng: {str(e)}")
        return redirect('xuat_nhaphang:don_dat_hang_khach_hang')

    items = CustomerOrder.objects.all().order_by('-ngay_dat')
    san_phams = SanPham.objects.all()
    mau_sons = MauSon.objects.all()
    return render(request, 'xuat_nhaphang/don_dat_hang_khach_hang.html', {
        'items': items,
        'san_phams': san_phams,
        'mau_sons': mau_sons,
        'today': timezone.now()
    })

def edit_order(request, ma_don):
    order = get_object_or_404(CustomerOrder, ma_don=ma_don)
    san_phams = SanPham.objects.all()
    mau_sons = MauSon.objects.all()
    
    if request.method == 'POST':
        # Implementation for saving edits can be added here if needed
        pass
        
    return render(request, 'xuat_nhaphang/chi_tiet_don_hang.html', {
        'order': order,
        'san_phams': san_phams,
        'mau_sons': mau_sons
    })

def tao_don_hang(request):
    san_phams = SanPham.objects.all()
    mau_sons = MauSon.objects.all()
    return render(request, 'xuat_nhaphang/chi_tiet_don_hang.html', {
        'order': None,
        'san_phams': san_phams,
        'mau_sons': mau_sons,
        'today': timezone.now()
    })

def tao_phieu_xuat_kho(request, ma_don=None):
    order = None
    if ma_don:
        order = get_object_or_404(CustomerOrder, ma_don=ma_don)
    
    san_phams = SanPham.objects.all()
    mau_sons = MauSon.objects.all()
    
    return render(request, 'xuat_nhaphang/lap_phieu_xuat_kho.html', {
        'order': order,
        'san_phams': san_phams,
        'mau_sons': mau_sons,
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
        items = items.filter(ma_don_hang_tham_chieu__nha_cung_cap_id=ncc_id)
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
                trang_thai = request.POST.get('trang_thai', 'DA_NHAP_KHO')
                ghi_chu = request.POST.get('ghi_chu')
                thue_vat = request.POST.get('thue_vat', 10)
                chung_tu_file = request.FILES.get('chung_tu_file')
                
                gr = GoodsReceipt.objects.create(
                    ma_don_hang_tham_chieu_id=po_id if po_id else None,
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
                so_luong_thucs = request.POST.getlist('so_luong_thuc[]')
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
                            so_luong_thuc_nhan=so_luong_thucs[i],
                            don_gia=don_gias[i],
                            chiet_khau=chiet_khaus[i] if i < len(chiet_khaus) else 0,
                            tinh_trang_bao_bi='BINH_THUONG'
                        )
                
                if po_id and trang_thai == 'DA_NHAP_KHO':
                    po = PurchaseOrder.objects.get(id=po_id)
                    po.trang_thai = 'DA_NHAN'
                    po.save()

                messages.success(request, f"Đã lập phiếu nhập {gr.ma_phieu_nhap} thành công!")
        except Exception as e:
            messages.error(request, f"Lỗi khi lập phiếu nhập: {str(e)}")
        return redirect('xuat_nhaphang:phieu_nhap_kho')

    nccs = NhaCungCap.objects.all()
    san_phams = SanPham.objects.all()
    mau_sons = MauSon.objects.all()
    loai_sons = LoaiSon.objects.all()
    return render(request, 'xuat_nhaphang/tao_phieu_nhap.html', {
        'nccs': nccs,
        'san_phams': san_phams,
        'mau_sons': mau_sons,
        'loai_sons': loai_sons,
        'today': timezone.now()
    })

def don_dat_hang_nha_cung_cap(request):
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
                chiet_khaus = request.POST.getlist('chiet_khau[]')
                
                for i in range(len(san_pham_ids)):
                    if san_pham_ids[i]:
                        PurchaseOrderItem.objects.create(
                            purchase_order=po,
                            san_pham_id=san_pham_ids[i],
                            so_luong_dat=so_luongs[i],
                            don_gia=don_gias[i],
                            chiet_khau=chiet_khaus[i]
                        )
                messages.success(request, f"Đã tạo đơn hàng {po.ma_don_hang} thành công!")
        except Exception as e:
            messages.error(request, f"Lỗi khi tạo đơn hàng: {str(e)}")
        return redirect('xuat_nhaphang:don_dat_hang_nha_cung_cap')

    items = PurchaseOrder.objects.all().order_by('-ngay_dat')
    nccs = NhaCungCap.objects.all()
    san_phams = SanPham.objects.all()
    mau_sons = MauSon.objects.all()
    return render(request, 'xuat_nhaphang/don_dat_hang_nha_cung_cap.html', {
        'items': items,
        'nccs': nccs,
        'san_phams': san_phams,
        'mau_sons': mau_sons
    })
