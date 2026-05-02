from .permissions import (
    ROLE_DELIVERY,
    can_access_namespace,
    can_access_dashboard,
    get_primary_role_label,
    has_any_role,
)


def role_navigation(request):
    user = getattr(request, "user", None)
    return {
        "current_role_label": get_primary_role_label(user),
        "can_access_dashboard": can_access_dashboard(user),
        "can_access_accounts": can_access_namespace(user, "quanlytaikhoan"),
        "can_access_suppliers": can_access_namespace(user, "quanlynhacungcap"),
        "can_access_products": can_access_namespace(user, "quanlysanpham"),
        "can_access_reports": can_access_namespace(user, "baocao"),
        "can_access_audit": can_access_namespace(user, "quanlykiemke"),
        "can_access_delivery": can_access_namespace(user, "trangthaigiaohang"),
        "can_access_inventory_flow": can_access_namespace(user, "xuat_nhaphang"),
        "can_update_delivery_status": has_any_role(user, {ROLE_DELIVERY}),
    }
