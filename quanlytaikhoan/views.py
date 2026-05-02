from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from trangchu.permissions import ROLE_PRIORITY

@login_required
def index(request):
    query = request.GET.get('q', '')
    username = request.GET.get('username', '')
    ma_nd = request.GET.get('ma_nd', '')
    full_name = request.GET.get('full_name', '')
    role = request.GET.get('role', '')
    status = request.GET.get('status', '')

    from trangchu.permissions import ROLE_OWNER, get_primary_role_name
    primary_role = get_primary_role_name(request.user)
    is_owner = request.user.is_superuser or primary_role == ROLE_OWNER

    users_list = User.objects.all().order_by('-id')

    # Restriction: If not owner/superuser, only see own account
    if not is_owner:
        users_list = users_list.filter(id=request.user.id)

    if ma_nd:
        # Extract numbers if they enter "U-001" or just "1"
        import re
        numeric_id = re.sub("[^0-9]", "", ma_nd)
        if numeric_id:
            users_list = users_list.filter(id=int(numeric_id))
    if username:
        users_list = users_list.filter(username__icontains=username)
    if full_name:
        users_list = users_list.filter(Q(first_name__icontains=full_name) | Q(last_name__icontains=full_name))
    if role:
        users_list = users_list.filter(groups__name=role)
    if status:
        is_active = True if status == 'active' else False
        users_list = users_list.filter(is_active=is_active)

    if query:
        users_list = users_list.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        )

    # Pagination
    paginator = Paginator(users_list, 8)
    page_number = request.GET.get('page')
    users = paginator.get_page(page_number)

    # Available Groups for the filter and form
    groups = list(Group.objects.filter(name__in=ROLE_PRIORITY))
    role_order = {name: index for index, name in enumerate(ROLE_PRIORITY)}
    groups.sort(key=lambda group: (role_order.get(group.name, len(role_order)), group.name))

    context = {
        'users': users,
        'groups': groups,
        'is_owner': is_owner,
        'search_values': {
            'ma_nd': ma_nd,
            'username': username,
            'full_name': full_name,
            'role': role,
            'status': status,
            'q': query,
        }
    }
    return render(request, 'quanlytaikhoan/index.html', context)

@login_required
def add_account(request):
    from trangchu.permissions import ROLE_OWNER, get_primary_role_name
    primary_role = get_primary_role_name(request.user)
    if not (request.user.is_superuser or primary_role == ROLE_OWNER):
        messages.error(request, "Bạn không có quyền thực hiện chức năng này!")
        return redirect('quanlytaikhoan:index')

    if request.method == 'POST':
        username = request.POST.get('username')
        full_name = request.POST.get('full_name')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        role_id = request.POST.get('role')

        if password != password_confirm:
            messages.error(request, "Mật khẩu xác nhận không khớp!")
            return redirect('quanlytaikhoan:index')

        if User.objects.filter(username=username).exists():
            messages.error(request, f"Tên đăng nhập '{username}' đã tồn tại.")
            return redirect('quanlytaikhoan:index')

        # Create user
        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=full_name  # Store full name in first_name
        )

        if role_id:
            group = Group.objects.get(id=role_id)
            user.groups.set([group])

        messages.success(request, f"Đã tạo tài khoản cho {full_name} thành công!")
        return redirect('quanlytaikhoan:index')
    return redirect('quanlytaikhoan:index')

@login_required
def edit_account(request, pk):
    user = get_object_or_404(User, pk=pk)
    
    # Permission check: Only owner or self can edit
    from trangchu.permissions import ROLE_OWNER, get_primary_role_name
    primary_role = get_primary_role_name(request.user)
    is_owner = request.user.is_superuser or primary_role == ROLE_OWNER
    
    if not (is_owner or request.user.id == user.id):
        messages.error(request, "Bạn không có quyền thực hiện chức năng này!")
        return redirect('quanlytaikhoan:index')

    if request.method == 'POST':
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        if not password:
            messages.error(request, "Vui lòng nhập mật khẩu mới!")
            return redirect('quanlytaikhoan:index')
            
        if password != password_confirm:
            messages.error(request, "Mật khẩu xác nhận không khớp!")
            return redirect('quanlytaikhoan:index')
            
        user.set_password(password)
        user.save()
        
        # If user changed their own password, update session hash to keep them logged in
        if request.user.id == user.id:
            update_session_auth_hash(request, user)
            
        messages.success(request, f"Đã đổi mật khẩu cho tài khoản {user.username} thành công!")
        return redirect('quanlytaikhoan:index')
    return redirect('quanlytaikhoan:index')

@login_required
def delete_account(request, pk):
    from xuat_nhaphang.models import GoodsReceipt
    
    user_to_delete = get_object_or_404(User, pk=pk)
    
    # Permission check: Only owner can delete
    from trangchu.permissions import ROLE_OWNER, get_primary_role_name
    primary_role = get_primary_role_name(request.user)
    is_owner = request.user.is_superuser or primary_role == ROLE_OWNER

    if not is_owner:
        messages.error(request, "Bạn không có quyền thực hiện chức năng này!")
        return redirect('quanlytaikhoan:index')

    # 1. Don't allow deleting self
    if user_to_delete == request.user:
        messages.error(request, "Bạn không thể tự xóa chính mình!")
        return redirect('quanlytaikhoan:index')
        
    # 2. Don't allow deleting superuser if not superuser
    if user_to_delete.is_superuser and not request.user.is_superuser:
        messages.error(request, "Bạn không có quyền xóa Quản trị viên hệ thống!")
        return redirect('quanlytaikhoan:index')
        
    # 3. Check for business activity (GoodsReceipt)
    if GoodsReceipt.objects.filter(nguoi_lap_phieu=user_to_delete).exists():
        messages.error(request, f"Không thể xóa tài khoản '{user_to_delete.username}' vì đã có hoạt động tạo phiếu nhập kho trong hệ thống. Hãy sử dụng chức năng 'Tạm dừng' thay vì xóa.")
        return redirect('quanlytaikhoan:index')
    
    username = user_to_delete.username
    user_to_delete.delete()
    messages.success(request, f"Đã xóa tài khoản '{username}' thành công.")
    return redirect('quanlytaikhoan:index')
