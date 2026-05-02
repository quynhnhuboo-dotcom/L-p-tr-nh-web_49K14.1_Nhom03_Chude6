from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from xuat_nhaphang.models import GoodsIssue
from .models import DonGiaoHang
from trangchu.models import ActivityLog

def index(request):
    q = request.GET.get('q', '')
    receiver = request.GET.get('receiver', '')
    status = request.GET.get('status', '')

    from django.db.models import Case, When, Value, IntegerField
    items = DonGiaoHang.objects.all().annotate(
        priority=Case(
            When(trang_thai__in=['DA_XUAT_KHO', 'DANG_GIAO'], then=Value(1)),
            default=Value(2),
            output_field=IntegerField(),
        )
    ).order_by('priority', '-ngay_dat_hang')

    from django.db.models import Q
    if q:
        items = items.filter(ma_don__icontains=q)
    if receiver:
        items = items.filter(nguon_nhan__icontains=receiver)
    if status:
        items = items.filter(trang_thai=status)

    from django.core.paginator import Paginator
    paginator = Paginator(items, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'trangthaigiaohang/index.html', {
        'items': page_obj.object_list,
        'page_obj': page_obj,
        'search_params': {
            'q': q,
            'receiver': receiver,
            'status': status
        }
    })

def view_delivery(request, delivery_id):
    return render(request, 'trangthaigiaohang/view_delivery.html', {'delivery_id': delivery_id})

def tao_don_giao_hang(request):
    if request.method == 'POST':
        try:
            ma_phieu_xuat = request.POST.get('ma_phieu_xuat')
            gi = get_object_or_404(GoodsIssue, ma_phieu_xuat=ma_phieu_xuat)
            
            nguon_nhan = request.POST.get('nguon_nhan')
            ma_don = request.POST.get('ma_don')
            so_dien_thoai = request.POST.get('so_dien_thoai')
            dia_chi = request.POST.get('dia_chi')
            ngay_dat_hang = request.POST.get('ngay_dat_hang')
            ghi_chu = request.POST.get('ghi_chu')
            
            if not ngay_dat_hang:
                from django.utils import timezone
                ngay_dat_hang = timezone.now()
            
            DonGiaoHang.objects.create(
                phieu_xuat_kho=gi,
                nguon_nhan=nguon_nhan,
                ma_don=ma_don,
                so_dien_thoai=so_dien_thoai,
                dia_chi=dia_chi,
                ngay_dat_hang=ngay_dat_hang,
                ghi_chu=ghi_chu
            )
            
            ActivityLog.objects.create(
                loai='DON_HANG',
                mo_ta=f"Khởi tạo đơn giao hàng {ma_phieu_xuat}",
                chi_tiet=f"Khách hàng: {nguon_nhan}",
                doi_tuong_lien_quan=ma_phieu_xuat,
                nguoi_thuc_hien=request.user.get_full_name() or request.user.username
            )

            messages.success(request, f"Đã tạo đơn giao hàng cho phiếu xuất {ma_phieu_xuat} thành công.")
        except Exception as e:
            messages.error(request, f"Lỗi tạo đơn giao hàng: {str(e)}")
            
        return redirect('xuat_nhaphang:phieu_xuat_kho')
    return redirect('xuat_nhaphang:phieu_xuat_kho')

def update_delivery_status(request):
    if request.method == 'POST':
        ma_phieu_giao = request.POST.get('ma_phieu_giao')
        trang_thai = request.POST.get('trang_thai')
        dgh = get_object_or_404(DonGiaoHang, ma_phieu_giao=ma_phieu_giao)
        if trang_thai in [choice[0] for choice in DonGiaoHang.TRANG_THAI_CHOICES]:
            dgh.trang_thai = trang_thai
            dgh.save()

            ActivityLog.objects.create(
                loai='DON_HANG',
                mo_ta=f"Cập nhật trạng thái giao hàng {ma_phieu_giao}",
                chi_tiet=f"Trạng thái mới: {dgh.get_trang_thai_display()}",
                doi_tuong_lien_quan=ma_phieu_giao,
                nguoi_thuc_hien=request.user.get_full_name() or request.user.username
            )

            messages.success(request, f"Đã cập nhật trạng thái đơn {ma_phieu_giao} thành công.")
    return redirect('trangthaigiaohang:index')

def api_get_don_giao_hang(request, ma_phieu_giao):
    dgh = get_object_or_404(DonGiaoHang, ma_phieu_giao=ma_phieu_giao)
    gi = dgh.phieu_xuat_kho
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
        'ma_phieu_giao': dgh.ma_phieu_giao,
        'ma_phieu_xuat': dgh.phieu_xuat_kho.ma_phieu_xuat,
        'nguon_nhan': dgh.nguon_nhan,
        'ma_don': dgh.ma_don or '',
        'so_dien_thoai': dgh.so_dien_thoai or '',
        'dia_chi': dgh.dia_chi or '',
        'ngay_dat_hang': dgh.ngay_dat_hang.strftime('%Y-%m-%dT%H:%M') if dgh.ngay_dat_hang else '',
        'ghi_chu': dgh.ghi_chu or '',
        'trang_thai': dgh.trang_thai,
        'tong_gia_tri': sum([i['thanh_tien'] for i in items]),
        'items': items
    }
    return JsonResponse(data)
