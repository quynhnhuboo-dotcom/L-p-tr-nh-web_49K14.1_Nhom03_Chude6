from django.shortcuts import render
from xuat_nhaphang.models import DongSanPham, SanPham, LoaiSon, DonViTinh, MauSon, DungTich
from django.db.models import Sum, Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json

def danhmucsanpham(request):
    # Filters
    dong_id = request.GET.get('dong')
    loai_id = request.GET.get('loai')
    q = request.GET.get('q', '')
    
    # Base query for DongSanPham
    dong_list = DongSanPham.objects.all()
    
    if dong_id:
        dong_list = dong_list.filter(id=dong_id)
        
    if q:
        dong_list = dong_list.filter(Q(ten_dong__icontains=q) | Q(ma_dong__icontains=q))
        
    # Prepare hierarchical data
    product_lines = []
    for dong in dong_list:
        products = SanPham.objects.filter(dong_san_pham=dong)
        
        if loai_id:
            # Skip if the line itself doesn't match the selected paint type
            if str(dong.loai_son_id) != str(loai_id):
                continue
            products = products.filter(loai_son_id=loai_id)
            
        total_stock = products.aggregate(Sum('so_luong_ton'))['so_luong_ton__sum'] or 0
        loai_son_name = dong.loai_son.ten_loai if dong.loai_son else "-"
        
        product_lines.append({
            'id': dong.id,
            'ma_dong': dong.ma_dong,
            'ten_dong': dong.ten_dong,
            'loai_son': loai_son_name,
            'total_stock': total_stock,
            'products': products
        })
            
    # Also handle products without a DongSanPham if any
    standalone_products = SanPham.objects.filter(dong_san_pham__isnull=True)
    if standalone_products.exists():
        if loai_id: standalone_products = standalone_products.filter(loai_son_id=loai_id)
        
        if standalone_products.exists():
            product_lines.append({
                'id': 0,
                'ten_dong': "Khác",
                'loai_son': "Hỗn hợp",
                'total_stock': standalone_products.aggregate(Sum('so_luong_ton'))['so_luong_ton__sum'] or 0,
                'products': standalone_products
            })

    context = {
        'product_lines': product_lines,
        'dong_choices': DongSanPham.objects.all(),
        'loai_choices': LoaiSon.objects.all(),
        'dvt_choices': DonViTinh.objects.all(),
        'mau_choices': MauSon.objects.all(),
        'dung_tich_choices': DungTich.objects.all(),
        'filter_params': {
            'dong': dong_id,
            'loai': loai_id,
            'q': q
        }
    }
    return render(request, 'quanlysanpham/danhmucsanpham.html', context)

@require_POST
def add_line(request):
    try:
        data = json.loads(request.body)
        ten_dong = data.get('ten_dong')
        loai_son_id = data.get('loai_son_id')
        
        if not ten_dong or not loai_son_id:
            return JsonResponse({'success': False, 'message': 'Thiếu thông tin bắt buộc'})
            
        dong = DongSanPham.objects.create(
            ten_dong=ten_dong,
            loai_son_id=loai_son_id
        )
        
        return JsonResponse({
            'success': True, 
            'message': 'Thêm dòng sản phẩm thành công',
            'id': dong.id,
            'ma_dong': dong.ma_dong,
            'ten_dong': dong.ten_dong
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

@require_POST
def add_product(request):
    try:
        data = json.loads(request.body)
        ten_phan_biet = data.get('ten_phan_biet', '')
        dong_id = data.get('dong_id')
        dung_tich_id = data.get('dung_tich_id')
        don_vi_tinh_id = data.get('don_vi_tinh_id')
        mau_son_id = data.get('mau_son_id')
        don_gia_nhap = data.get('don_gia_nhap', 0)
        ti_le_loi_nhuan = data.get('ti_le_loi_nhuan', 25)
        muc_ton_kho_to_thieu = data.get('muc_ton_kho_to_thieu', 10)

        dong = DongSanPham.objects.get(id=dong_id)
        # Use the LoaiSon from the DongSanPham instead of a separate dropdown
        loai = dong.loai_son
        if not loai:
            return JsonResponse({'success': False, 'message': 'Dòng sản phẩm chưa được thiết lập loại sơn'})

        dung_tich = DungTich.objects.get(id=dung_tich_id)
        dvt = DonViTinh.objects.get(id=don_vi_tinh_id)
        mau = MauSon.objects.get(id=mau_son_id) if mau_son_id else None

        # Format: Tên loại sơn + Tên dòng sản phẩm + Tên phân biệt
        # Example: SƠN NGOẠI THẤT SIÊU BÓNG + ALEX ULTRA PRO EX
        ten_san_pham = f"{loai.ten_loai.upper()} {dong.ten_dong.upper()}"
        if ten_phan_biet:
            ten_san_pham += f" {ten_phan_biet.upper()}"

        product = SanPham.objects.create(
            ten_san_pham=ten_san_pham,
            ten_phan_biet=ten_phan_biet,
            dong_san_pham=dong,
            loai_son=loai,
            dung_tich=dung_tich,
            don_vi_tinh=dvt,
            mau_son=mau,
            don_gia_nhap=don_gia_nhap,
            ti_le_loi_nhuan=ti_le_loi_nhuan,
            muc_ton_kho_to_thieu=muc_ton_kho_to_thieu
        )

        return JsonResponse({
            'success': True,
            'message': 'Thêm sản phẩm thành công',
            'id': product.id,
            'ma_san_pham': product.ma_san_pham,
            'ten_san_pham': product.ten_san_pham
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

@require_POST
def delete_product(request, product_id):
    try:
        san_pham = SanPham.objects.get(id=product_id)
        
        # Check if it has related orders or receipts/issues
        from xuat_nhaphang.models import CustomerOrderItem, PurchaseOrderItem, GoodsReceiptItem, GoodsIssueItem
        
        has_orders = CustomerOrderItem.objects.filter(san_pham=san_pham).exists() or \
                     PurchaseOrderItem.objects.filter(san_pham=san_pham).exists()
                     
        has_receipts_issues = GoodsReceiptItem.objects.filter(san_pham=san_pham).exists() or \
                              GoodsIssueItem.objects.filter(san_pham=san_pham).exists()
                              
        if has_orders or has_receipts_issues:
            return JsonResponse({
                'success': False, 
                'message': 'Sản phẩm đã phát sinh đơn hàng hoặc giao dịch kho, không thể xóa!'
            })
            
        san_pham.delete()
        return JsonResponse({'success': True, 'message': 'Xóa sản phẩm thành công'})
    except SanPham.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Không tìm thấy sản phẩm'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

@require_POST
def delete_line(request, line_id):
    try:
        dong = DongSanPham.objects.get(id=line_id)
        
        # Check if it has products
        has_products = SanPham.objects.filter(dong_san_pham=dong).exists()
        
        if has_products:
            return JsonResponse({
                'success': False, 
                'message': 'Dòng sản phẩm này đang chứa sản phẩm, vui lòng xóa hết sản phẩm bên trong trước khi xóa dòng!'
            })
            
        dong.delete()
        return JsonResponse({'success': True, 'message': 'Xóa dòng sản phẩm thành công'})
    except DongSanPham.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Không tìm thấy dòng sản phẩm'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

def tonkho(request):
    q = request.GET.get('q', '')
    batch = request.GET.get('batch', '')
    status_filter = request.GET.get('status', '')

    products = SanPham.objects.all().order_by('ten_san_pham')
    
    if q:
        from django.db.models import Q
        products = products.filter(
            Q(ten_san_pham__icontains=q) | 
            Q(ma_san_pham__icontains=q)
        )
    
    if batch:
        products = products.filter(ma_lo__icontains=batch)
    
    inventory_data = []
    for p in products:
        status = "An toàn"
        status_class = "status-safe"
        
        # Logic for status
        if p.so_luong_ton <= p.muc_ton_kho_to_thieu * 0.3:
            status = "Nguy cấp"
            status_class = "status-danger"
        elif p.so_luong_ton <= p.muc_ton_kho_to_thieu:
            status = "Thiếu nhẹ"
            status_class = "status-warning"
            
        inventory_data.append({
            'product': p,
            'status': status,
            'status_class': status_class
        })
        
    context = {
        'inventory_data': inventory_data
    }
    return render(request, 'quanlysanpham/tonkho.html', context)

from django.utils import timezone
from xuat_nhaphang.models import GoodsReceiptItem

def canhbaohansudung(request):
    # Query receipt items which contain batch and expiry info
    receipt_items = GoodsReceiptItem.objects.select_related('san_pham', 'san_pham__dung_tich').all().order_by('han_su_dung')
    
    today = timezone.now().date()
    expiry_data = []
    
    for item in receipt_items:
        days_left = (item.han_su_dung - today).days
        
        status = "An toàn"
        status_class = "status-safe"
        
        if days_left < 0:
            status = "Đã hết hạn"
            status_class = "status-danger"
        elif days_left <= 7:
            status = "Khẩn cấp"
            status_class = "status-danger"
        elif days_left <= 30:
            status = "Chú ý"
            status_class = "status-warning"
            
        expiry_data.append({
            'item': item,
            'days_left': days_left,
            'status': status,
            'status_class': status_class
        })
        
    context = {
        'expiry_data': expiry_data
    }
    return render(request, 'quanlysanpham/canhbaohansudung.html', context)

def caidatcanhbao(request):
    # For now, just render the settings page
    # In a real app, we'd fetch these from a settings model
    loai_son = LoaiSon.objects.all()
    
    context = {
        'loai_son': loai_son
    }
    return render(request, 'quanlysanpham/caidatcanhbao.html', context)

def quanlymausac(request):
    mau_son_list = MauSon.objects.all().order_by('-id')
    
    total_colors = mau_son_list.count()
    active_colors = mau_son_list.filter(trang_thai='HOAT_DONG').count()
    inactive_colors = mau_son_list.filter(trang_thai='NGUNG_HOAT_DONG').count()
    
    context = {
        'mau_son_list': mau_son_list,
        'loai_choices': LoaiSon.objects.all(),
        'stats': {
            'total': total_colors,
            'active': active_colors,
            'inactive': inactive_colors
        }
    }
    return render(request, 'quanlysanpham/quanlymausac.html', context)

@require_POST
def add_color(request):
    try:
        data = json.loads(request.body)
        ten_mau = data.get('ten_mau')
        hex_code = data.get('hex_code', '#FFFFFF')
        mo_ta = data.get('mo_ta', '')
        loai_son_id = data.get('loai_son_id')
        trang_thai = data.get('trang_thai', 'HOAT_DONG')
        
        if not ten_mau:
            return JsonResponse({'success': False, 'message': 'Tên màu là bắt buộc'})
            
        mau = MauSon.objects.create(
            ten_mau=ten_mau,
            hex_code=hex_code,
            mo_ta=mo_ta,
            loai_son_id=loai_son_id,
            trang_thai=trang_thai
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Thêm màu sắc mới thành công',
            'id': mau.id,
            'ma_mau': mau.ma_mau
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

def get_color_details(request, color_id):
    try:
        mau = MauSon.objects.get(id=color_id)
        return JsonResponse({
            'success': True,
            'id': mau.id,
            'ten_mau': mau.ten_mau,
            'ma_mau': mau.ma_mau,
            'hex_code': mau.hex_code,
            'mo_ta': mau.mo_ta,
            'loai_son_id': mau.loai_son_id,
            'trang_thai': mau.trang_thai
        })
    except MauSon.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Không tìm thấy màu sắc'})

@require_POST
def update_color(request, color_id):
    try:
        mau = MauSon.objects.get(id=color_id)
        data = json.loads(request.body)
        
        mau.ten_mau = data.get('ten_mau', mau.ten_mau)
        mau.hex_code = data.get('hex_code', mau.hex_code)
        mau.mo_ta = data.get('mo_ta', mau.mo_ta)
        mau.loai_son_id = data.get('loai_son_id', mau.loai_son_id)
        mau.trang_thai = data.get('trang_thai', mau.trang_thai)
        mau.save()
        
        return JsonResponse({'success': True, 'message': 'Cập nhật màu sắc thành công'})
    except MauSon.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Không tìm thấy màu sắc'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})
