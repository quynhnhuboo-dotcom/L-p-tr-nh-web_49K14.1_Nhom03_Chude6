ROLE_OWNER = "Chủ cửa hàng"
ROLE_WAREHOUSE = "Nhân viên kho"
ROLE_DELIVERY = "Nhân viên giao hàng"

ROLE_DISPLAY_NAMES = {
    ROLE_OWNER: "Chủ cửa hàng",
    ROLE_WAREHOUSE: "Nhân viên kho",
    ROLE_DELIVERY: "Nhân viên giao hàng",
}

LEGACY_GROUP_NAME_MAP = {
    "Quản trị viên": ROLE_OWNER,
    "Nhân viên Kho": ROLE_WAREHOUSE,
    "Nhân viên Giao hàng": ROLE_DELIVERY,
}

ROLE_PRIORITY = [
    ROLE_OWNER,
    ROLE_WAREHOUSE,
    ROLE_DELIVERY,
]

ROLE_ALLOWED_NAMESPACES = {
    ROLE_OWNER: {
        "trangchu",
        "quanlytaikhoan",
        "quanlykiemke",
        "baocao",
        "quanlynhacungcap",
        "quanlysanpham",
        "xuat_nhaphang",
        "trangthaigiaohang",
    },
    ROLE_WAREHOUSE: {"trangchu", "quanlynhacungcap", "quanlysanpham", "xuat_nhaphang", "quanlytaikhoan"},
    ROLE_DELIVERY: {"trangchu", "trangthaigiaohang", "quanlytaikhoan"},
}

PUBLIC_ROUTES = {
    ("trangchu", "index"),
    ("trangchu", "login"),
}


def normalize_group_name(group_name):
    return LEGACY_GROUP_NAME_MAP.get(group_name, group_name)


def get_user_role_names(user):
    if not getattr(user, "is_authenticated", False):
        return []
    role_names = []
    for group_name in user.groups.values_list("name", flat=True):
        normalized = normalize_group_name(group_name)
        if normalized not in role_names:
            role_names.append(normalized)
    return role_names


def get_primary_role_name(user):
    if getattr(user, "is_superuser", False):
        return ROLE_OWNER

    role_names = get_user_role_names(user)
    for role_name in ROLE_PRIORITY:
        if role_name in role_names:
            return role_name
    return ""


def get_primary_role_label(user):
    role_name = get_primary_role_name(user)
    return ROLE_DISPLAY_NAMES.get(role_name, "Chưa phân quyền")


def has_any_role(user, allowed_roles):
    if getattr(user, "is_superuser", False):
        return True
    return any(role_name in get_user_role_names(user) for role_name in allowed_roles)


def can_access_namespace(user, namespace):
    if not namespace:
        return False
    if getattr(user, "is_superuser", False):
        return True
    if namespace == "trangchu":
        return getattr(user, "is_authenticated", False)

    user_roles = get_user_role_names(user)
    for role_name in user_roles:
        if namespace in ROLE_ALLOWED_NAMESPACES.get(role_name, set()):
            return True
    return False


def get_default_url(user):
    role_name = get_primary_role_name(user)
    if role_name == ROLE_WAREHOUSE:
        return "quanlysanpham:danhmucsanpham"
    elif role_name == ROLE_DELIVERY:
        return "trangthaigiaohang:index"
    return "trangchu:dashboard"


def can_access_dashboard(user):
    if getattr(user, "is_superuser", False):
        return True
    return has_any_role(user, {ROLE_OWNER})
