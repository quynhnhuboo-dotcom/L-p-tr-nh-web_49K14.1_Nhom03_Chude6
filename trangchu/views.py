from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.db.models import F

def index(request):
    return render(request, 'trangchu/index.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            from .permissions import get_default_url
            return redirect(get_default_url(user))
        else:
            messages.error(request, "Tên đăng nhập hoặc mật khẩu không chính xác.")
            return render(request, 'trangchu/login.html')
            
    return render(request, 'trangchu/login.html')

def dashboard(request):
    from .permissions import can_access_dashboard, get_default_url
    if not can_access_dashboard(request.user):
        messages.error(request, "Tài khoản của bạn không có quyền truy cập tổng quan.")
        return redirect(get_default_url(request.user))
    from django.utils import timezone
    from datetime import timedelta, date
    from django.db.models import Sum, Count, Q
    from xuat_nhaphang.models import (
        SanPham, CustomerOrder, CustomerOrderItem,
        GoodsReceipt, GoodsReceiptItem, GoodsIssue
    )
    from quanlynhacungcap.models import NhaCungCap
    from .models import ActivityLog

    today = timezone.now().date()

    # ── 1. TỔNG QUAN KHO ──────────────────────────────────────────────────────
    all_products = SanPham.objects.all()
    tong_ton_kho = all_products.aggregate(total=Sum('so_luong_ton'))['total'] or 0

    # Giá trị tồn kho = Σ(so_luong_ton × don_gia_nhap)
    gia_tri_ton = sum(p.so_luong_ton * p.don_gia_nhap for p in all_products)

    # Cảnh báo tồn kho tối thiểu
    ton_toi_thieu_qs = all_products.filter(so_luong_ton__lte=F('muc_ton_kho_to_thieu'))
    dem_ton_toi_thieu = ton_toi_thieu_qs.count()

    # Sắp hết hạn (lấy từ GoodsReceiptItem) - distinct by san_pham
    sap_het_han_ids = GoodsReceiptItem.objects.filter(
        han_su_dung__lte=today + timedelta(days=30),
        han_su_dung__gte=today
    ).values_list('san_pham_id', flat=True).distinct()
    dem_sap_het_han = sap_het_han_ids.count()


    # ── 2. CẢNH BÁO TỒN KHO (list hiển thị) ──────────────────────────────────
    canh_bao_ton_kho = []
    for p in all_products.order_by('so_luong_ton')[:6]:
        if p.so_luong_ton == 0:
            canh_bao_ton_kho.append({'product': p, 'het_hang': True})
        elif p.so_luong_ton <= p.muc_ton_kho_to_thieu:
            canh_bao_ton_kho.append({'product': p, 'het_hang': False})

    # ── 3. ĐƠN HÀNG CẦN XỬ LÝ ────────────────────────────────────────────────
    don_can_xu_ly = CustomerOrder.objects.filter(
        trang_thai__in=['CHO_XU_LY', 'DA_XUAT_1_PHAN']
    ).order_by('-ngay_dat')[:10]

    # Enrich orders with product summary and total
    don_hang_data = []
    for don in don_can_xu_ly:
        items = don.items.all().select_related('san_pham')
        ten_sp = ', '.join([i.san_pham.ten_san_pham[:25] for i in items[:2]])
        if items.count() > 2:
            ten_sp += f' +{items.count()-2} SP'
        tong_sl = sum(i.so_luong for i in items)
        don_hang_data.append({
            'don': don,
            'ten_sp': ten_sp or '—',
            'tong_sl': tong_sl,
            'tong_tien': don.get_total_value(),
        })

    # ── 4. DOANH SỐ THÁNG NÀY (đơn đã xuất thành công) ──────────────────────
    thang_nay = today.replace(day=1)
    thang_truoc_end = thang_nay - timedelta(days=1)
    thang_truoc_start = thang_truoc_end.replace(day=1)

    def tong_doanh_thu(start, end):
        don_da_xuat = CustomerOrder.objects.filter(
            trang_thai='DA_XUAT',
            ngay_dat__date__gte=start,
            ngay_dat__date__lte=end
        )
        return sum(d.get_total_value() for d in don_da_xuat)

    doanh_thu_thang_nay = tong_doanh_thu(thang_nay, today)
    doanh_thu_thang_truoc = tong_doanh_thu(thang_truoc_start, thang_truoc_end)

    # Phần trăm tăng/giảm
    if doanh_thu_thang_truoc > 0:
        pct_change = ((doanh_thu_thang_nay - doanh_thu_thang_truoc) / doanh_thu_thang_truoc) * 100
    else:
        pct_change = 0

    # Doanh thu theo tuần trong tháng (4 tuần)
    doanh_thu_tuan = []
    for week in range(4):
        start_w = thang_nay + timedelta(weeks=week)
        end_w = min(start_w + timedelta(days=6), today)
        doanh_thu_tuan.append(float(tong_doanh_thu(start_w, end_w)))

    # ── 5. NHẬP XUẤT 7 NGÀY QUA ───────────────────────────────────────────────
    labels_7d, nhap_7d, xuat_7d = [], [], []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        labels_7d.append(d.strftime('%d/%m'))
        nhap = GoodsReceiptItem.objects.filter(
            goods_receipt__ngay_nhap__date=d
        ).aggregate(total=Sum('so_luong_thuc_nhan'))['total'] or 0
        xuat = GoodsIssue.objects.filter(ngay_xuat__date=d).count()
        nhap_7d.append(nhap)
        xuat_7d.append(xuat)

    # ── 6. NHÀ CUNG CẤP ──────────────────────────────────────────────────────
    nha_cung_cap_list = NhaCungCap.objects.filter(trang_thai='HOP_TAC').order_by('-id')[:5]
    ncc_data = []
    for ncc in nha_cung_cap_list:
        last_receipt = GoodsReceipt.objects.filter(
            ma_don_hang_tham_chieu__nha_cung_cap=ncc
        ).order_by('-ngay_nhap').first()
        ncc_data.append({
            'ncc': ncc,
            'lan_nhap_cuoi': last_receipt.ngay_nhap.strftime('%d/%m/%Y') if last_receipt else '—'
        })

    # ── 7. THEO DÕI VẬN CHUYỂN ───────────────────────────────────────────────
    latest_issues = GoodsIssue.objects.all().order_by('-ngay_xuat')[:5]
    van_chuyen_data = []
    for issue in latest_issues:
        van_chuyen_data.append({
            'ma_van_don': issue.ma_phieu_xuat.replace('GI-', 'VD-'),
            'nguoi_nhan': issue.khach_hang_id,
            'dia_chi': issue.dia_chi,
            'trang_thai': 'Đang giao' if issue.ngay_xuat.date() == today else 'Đã giao',
            'du_kien': issue.ngay_xuat + timedelta(days=1),
        })

    # ── 8. HOẠT ĐỘNG GẦN ĐÂY ─────────────────────────────────────────────────
    hoat_dong = ActivityLog.objects.all()[:8]

    context = {
        # Tổng quan kho
        'tong_ton_kho': tong_ton_kho,
        'gia_tri_ton': gia_tri_ton,
        'dem_ton_toi_thieu': dem_ton_toi_thieu,
        'dem_sap_het_han': dem_sap_het_han,
        'canh_bao_ton_kho': canh_bao_ton_kho,
        # Đơn hàng
        'don_hang_data': don_hang_data,
        'tong_don_can_xu_ly': don_can_xu_ly.count(),
        # Vận chuyển
        'van_chuyen_data': van_chuyen_data,
        # Doanh số
        'doanh_thu_thang_nay': doanh_thu_thang_nay,
        'doanh_thu_thang_truoc': doanh_thu_thang_truoc,
        'pct_change': round(pct_change, 1),
        'doanh_thu_tuan_json': doanh_thu_tuan,
        'thang_hien_tai': today.month,
        # Nhập xuất 7 ngày
        'labels_7d_json': labels_7d,
        'nhap_7d_json': nhap_7d,
        'xuat_7d_json': xuat_7d,
        # Nhà cung cấp
        'ncc_data': ncc_data,
        # Hoạt động
        'hoat_dong': hoat_dong,
    }
    return render(request, 'trangchu/dashboard.html', context)


@require_GET
def tra_cuu_don_hang(request):
    """API endpoint to look up a customer order by ma_don."""
    from xuat_nhaphang.models import CustomerOrder, GoodsIssue
    from trangthaigiaohang.models import DonGiaoHang
    from datetime import timedelta

    ma_don = request.GET.get('ma_don', '').strip().upper()
    if not ma_don:
        return JsonResponse({'found': False, 'error': 'Vui lòng nhập mã đơn hàng.'})

    try:
        order = CustomerOrder.objects.get(ma_don=ma_don)
        # Compute expected delivery: 3 working days from order date
        ngay_dat = order.ngay_dat
        ngay_du_kien = ngay_dat + timedelta(days=3)

        # Build status display map
        status_labels = {
            'CHO_XU_LY': 'Chờ xử lý',
            'DA_XUAT_1_PHAN': 'Đã xuất 1 phần',
            'DA_XUAT': 'Đã xuất kho',
            'HUY': 'Đã hủy',
        }

        # Build timeline
        timeline = []
        timeline.append({
            'title': 'Đơn hàng đã được tạo',
            'time': ngay_dat.strftime('%d/%m/%Y %H:%M'),
            'active': False,
        })

        linked_issues = GoodsIssue.objects.filter(ma_don_hang_tham_chieu=ma_don).order_by('ngay_xuat')
        for issue in linked_issues:
            timeline.append({
                'title': f'Xuất kho — Phiếu {issue.ma_phieu_xuat}',
                'time': issue.ngay_xuat.strftime('%d/%m/%Y %H:%M'),
                'active': False,
            })

        current_status = status_labels.get(order.trang_thai, order.trang_thai)
        timeline.append({
            'title': current_status,
            'time': 'Trạng thái hiện tại',
            'active': True,
        })

        return JsonResponse({
            'found': True,
            'ma_don': order.ma_don,
            'ten_khach_hang': order.ten_khach_hang,
            'so_dien_thoai': order.so_dien_thoai,
            'dia_chi': order.dia_chi,
            'ngay_dat': ngay_dat.strftime('%d/%m/%Y %H:%M'),
            'ngay_du_kien_giao': ngay_du_kien.strftime('%d/%m/%Y'),
            'trang_thai': current_status,
            'trang_thai_code': order.trang_thai,
            'timeline': timeline,
        })

    except CustomerOrder.DoesNotExist:
        # Try searching in DonGiaoHang
        try:
            dgh = DonGiaoHang.objects.get(ma_phieu_giao=ma_don)
            ngay_dat = dgh.ngay_dat_hang
            ngay_du_kien = ngay_dat + timedelta(days=2)

            timeline = []
            # Step 1: Exported
            timeline.append({
                'title': 'Đã xuất kho',
                'time': dgh.phieu_xuat_kho.ngay_xuat.strftime('%d/%m/%Y %H:%M'),
                'active': dgh.trang_thai == 'DA_XUAT_KHO',
            })

            # Step 2: Shipping
            if dgh.trang_thai in ['DANG_GIAO', 'DA_GIAO']:
                timeline.append({
                    'title': 'Đang giao hàng',
                    'time': 'Hàng đang trên đường vận chuyển',
                    'active': dgh.trang_thai == 'DANG_GIAO',
                })

            # Step 3: Delivered or Cancelled
            if dgh.trang_thai == 'DA_GIAO':
                timeline.append({
                    'title': 'Giao hàng thành công',
                    'time': 'Khách hàng đã nhận được hàng',
                    'active': True,
                })
            elif dgh.trang_thai == 'HUY':
                timeline.append({
                    'title': 'Đơn hàng đã hủy',
                    'time': 'Đơn hàng không thể giao',
                    'active': True,
                })

            return JsonResponse({
                'found': True,
                'ma_don': dgh.ma_phieu_giao,
                'ten_khach_hang': dgh.nguon_nhan,
                'so_dien_thoai': dgh.so_dien_thoai,
                'dia_chi': dgh.dia_chi,
                'ngay_dat': ngay_dat.strftime('%d/%m/%Y %H:%M'),
                'ngay_du_kien_giao': ngay_du_kien.strftime('%d/%m/%Y'),
                'trang_thai': dgh.get_trang_thai_display(),
                'trang_thai_code': dgh.trang_thai,
                'timeline': timeline,
            })
        except DonGiaoHang.DoesNotExist:
            return JsonResponse({'found': False, 'error': f'Không tìm thấy thông tin cho mã "{ma_don}".'})
