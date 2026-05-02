from django.shortcuts import render
from django.utils import timezone
from datetime import datetime
from xuat_nhaphang.models import GoodsReceipt, GoodsReceiptItem, GoodsIssue, GoodsIssueItem
from django.db.models import Sum, F

def get_date_range(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    quick_filter = request.GET.get('quick_filter')
    
    today = timezone.now().date()
    
    if quick_filter == 'today':
        start_date = today.strftime('%Y-%m-%d')
        end_date = today.strftime('%Y-%m-%d')
    elif quick_filter == 'this_week':
        start_date = (today - timezone.timedelta(days=today.weekday())).strftime('%Y-%m-%d')
        end_date = today.strftime('%Y-%m-%d')
    elif quick_filter == 'this_month':
        start_date = today.replace(day=1).strftime('%Y-%m-%d')
        end_date = today.strftime('%Y-%m-%d')
    elif quick_filter == 'this_year':
        start_date = today.replace(month=1, day=1).strftime('%Y-%m-%d')
        end_date = today.strftime('%Y-%m-%d')
    
    if not start_date or not end_date:
        start_date = today.replace(day=1).strftime('%Y-%m-%d')
        end_date = today.strftime('%Y-%m-%d')
        
    return start_date, end_date, quick_filter

def baocao_nhapkho(request):
    start_date, end_date, quick_filter = get_date_range(request)
    
    receipt_items = GoodsReceiptItem.objects.filter(
        goods_receipt__ngay_nhap__date__range=[start_date, end_date],
        goods_receipt__trang_thai='DA_NHAP_KHO'
    ).select_related('goods_receipt', 'san_pham', 'goods_receipt__ma_don_hang_tham_chieu__nha_cung_cap')
    # Aggregate by unit
    unit_totals = receipt_items.values('san_pham__don_vi_tinh__ten_dvt').annotate(total_qty=Sum('so_luong_thuc_nhan'))
    
    # Calculate totals and add as attribute for template
    total_value = 0
    for item in receipt_items:
        item.total_item_value = item.so_luong_thuc_nhan * item.don_gia
        total_value += item.total_item_value
    
    total_orders = receipt_items.values('goods_receipt').distinct().count()
    
    context = {
        'start_date': start_date, 'end_date': end_date, 'quick_filter': quick_filter,
        'receipt_items': receipt_items, 'unit_totals': unit_totals,
        'total_value': total_value, 'total_orders': total_orders,
    }
    return render(request, 'baocao/nhapkho.html', context)

def baocao_xuatkho(request):
    start_date, end_date, quick_filter = get_date_range(request)
    
    issue_items = GoodsIssueItem.objects.filter(
        goods_issue__ngay_xuat__date__range=[start_date, end_date]
    ).select_related('goods_issue', 'san_pham', 'san_pham__don_vi_tinh')
    
    # Aggregate by unit
    unit_totals = issue_items.values('san_pham__don_vi_tinh__ten_dvt').annotate(total_qty=Sum('so_luong_xuat'))
    
    total_value = 0
    for item in issue_items:
        item.total_item_value = item.so_luong_xuat * item.don_gia
        total_value += item.total_item_value
        
    total_orders = issue_items.values('goods_issue').distinct().count()
    
    context = {
        'start_date': start_date, 'end_date': end_date, 'quick_filter': quick_filter,
        'issue_items': issue_items, 'unit_totals': unit_totals,
        'total_value': total_value, 'total_orders': total_orders,
    }
    return render(request, 'baocao/xuatkho.html', context)

def baocao_doanhthu(request):
    start_date, end_date, quick_filter = get_date_range(request)
    
    # Revenue is calculated from all sales (All GoodsIssue are treated as sales per user request)
    sale_items = GoodsIssueItem.objects.filter(
        goods_issue__ngay_xuat__date__range=[start_date, end_date]
    ).select_related('goods_issue', 'san_pham')
    
    total_revenue = 0
    for item in sale_items:
        item.total_item_value = item.so_luong_xuat * item.don_gia
        total_revenue += item.total_item_value
        
    total_orders = sale_items.values('goods_issue').distinct().count()
    
    # Profit calculation based on SanPham.don_gia_nhap
    total_cost = sum(item.so_luong_xuat * (item.san_pham.don_gia_nhap or 0) for item in sale_items)
    total_profit = total_revenue - total_cost

    # Data for Line Chart (Daily Revenue) - Aggregating in Python for better compatibility
    revenue_by_date = {}
    for item in sale_items:
        day = item.goods_issue.ngay_xuat.date()
        val = float(item.so_luong_xuat * item.don_gia)
        revenue_by_date[day] = revenue_by_date.get(day, 0) + val
    
    # Sort chronologically by the date object
    sorted_days = sorted(revenue_by_date.keys())
    chart_labels = [d.strftime('%d/%m') for d in sorted_days]
    chart_data = [revenue_by_date[d] for d in sorted_days]
    
    context = {
        'start_date': start_date, 'end_date': end_date, 'quick_filter': quick_filter,
        'sale_items': sale_items, 'total_revenue': total_revenue,
        'total_orders': total_orders, 'total_profit': total_profit,
        'total_cost': total_cost, 'chart_labels': chart_labels,
        'chart_data': chart_data,
    }
    return render(request, 'baocao/doanhthu.html', context)
