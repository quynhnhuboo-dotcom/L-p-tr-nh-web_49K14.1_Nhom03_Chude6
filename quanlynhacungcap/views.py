from django.shortcuts import render, redirect, get_object_or_404
from .models import NhaCungCap
from django.contrib import messages
from django.db.models import Q

from .forms import NhaCungCapForm

from django.core.paginator import Paginator

def index(request):
    query = request.GET.get('q', '')
    ma_ncc = request.GET.get('ma_ncc', '')
    ten_ncc = request.GET.get('ten_ncc', '')
    email = request.GET.get('email', '')
    sdt = request.GET.get('sdt', '')
    dia_chi = request.GET.get('dia_chi', '')
    trang_thai = request.GET.get('trang_thai', '')

    suppliers_list = NhaCungCap.objects.all().order_by('-id')

    if ma_ncc:
        suppliers_list = suppliers_list.filter(ma_ncc__icontains=ma_ncc)
    if ten_ncc:
        suppliers_list = suppliers_list.filter(ten_ncc__icontains=ten_ncc)
    if email:
        suppliers_list = suppliers_list.filter(email__icontains=email)
    if sdt:
        suppliers_list = suppliers_list.filter(so_dien_thoai__icontains=sdt)
    if dia_chi:
        suppliers_list = suppliers_list.filter(dia_chi__icontains=dia_chi)
    if trang_thai:
        suppliers_list = suppliers_list.filter(trang_thai=trang_thai)
    
    if query:
        suppliers_list = suppliers_list.filter(
            Q(ma_ncc__icontains=query) |
            Q(ten_ncc__icontains=query) |
            Q(so_dien_thoai__icontains=query) |
            Q(email__icontains=query) |
            Q(dia_chi__icontains=query)
        )

    # Pagination
    paginator = Paginator(suppliers_list, 5)
    page_number = request.GET.get('page')
    suppliers = paginator.get_page(page_number)

    context = {
        'suppliers': suppliers,
        'search_values': {
            'ma_ncc': ma_ncc,
            'ten_ncc': ten_ncc,
            'email': email,
            'sdt': sdt,
            'dia_chi': dia_chi,
            'trang_thai': trang_thai,
            'q': query,
        }
    }
    return render(request, 'quanlynhacungcap/index.html', context)

def add_ncc(request):
    if request.method == 'POST':
        form = NhaCungCapForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thêm nhà cung cấp thành công!')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{form.fields[field].label or field}: {error}")
        return redirect('quanlynhacungcap:index')
    return redirect('quanlynhacungcap:index')

def edit_ncc(request, pk):
    supplier = get_object_or_404(NhaCungCap, pk=pk)
    if request.method == 'POST':
        form = NhaCungCapForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cập nhật nhà cung cấp thành công!')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{form.fields[field].label or field}: {error}")
        return redirect('quanlynhacungcap:index')
    return redirect('quanlynhacungcap:index')

def delete_ncc(request, pk):
    supplier = get_object_or_404(NhaCungCap, pk=pk)
    
    # Check for associated transactions in PurchaseOrder
    from xuat_nhaphang.models import PurchaseOrder
    if PurchaseOrder.objects.filter(nha_cung_cap=supplier).exists():
        messages.error(request, f"Không thể xóa nhà cung cấp '{supplier.ten_ncc}' vì đã có đơn đặt hàng liên quan.")
        return redirect('quanlynhacungcap:index')
        
    supplier.delete()
    messages.success(request, 'Xóa nhà cung cấp thành công!')
    return redirect('quanlynhacungcap:index')
