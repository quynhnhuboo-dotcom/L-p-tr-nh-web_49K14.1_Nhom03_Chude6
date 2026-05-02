from django.conf import settings
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect

from .permissions import PUBLIC_ROUTES, can_access_namespace


class RoleAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        match = request.resolver_match
        if match is None:
            return None

        namespace = match.namespace or match.app_name or ""
        url_name = match.url_name or ""

        if request.path.startswith("/admin/"):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path(), settings.LOGIN_URL)
            if request.user.is_superuser:
                return None
            messages.error(request, "Tai khoan nay khong duoc phep vao Django admin.")
            from .permissions import get_default_url
            return redirect(get_default_url(request.user))

        if (namespace, url_name) in PUBLIC_ROUTES:
            return None

        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), settings.LOGIN_URL)

        if can_access_namespace(request.user, namespace):
            return None

        messages.error(request, "Tai khoan cua ban khong co quyen truy cap chuc nang nay.")
        from .permissions import get_default_url
        return redirect(get_default_url(request.user))
