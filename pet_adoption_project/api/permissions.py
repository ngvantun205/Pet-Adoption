# api/permissions.py
from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Quyền tùy chỉnh: Chỉ cho phép chủ sở hữu của đối tượng được phép
    chỉnh sửa nó. Những người khác chỉ được phép đọc (Read-only).
    """
    def has_object_permission(self, request, view, obj):
        # Quyền ĐỌC (GET, HEAD, OPTIONS) luôn được cho phép
        if request.method in permissions.SAFE_METHODS:
            return True

        # Quyền VIẾT (POST, PUT, PATCH, DELETE) chỉ được cho phép
        # nếu user của đối tượng = user đang gửi request
        return obj.user == request.user

class IsPetPostOwner(permissions.BasePermission):
    """
    Quyền tùy chỉnh: Chỉ cho phép chủ sở hữu của BÀI ĐĂNG THÚ CƯNG
    (Giver) được phép chỉnh sửa yêu cầu (AdoptionRequest).
    """
    def has_object_permission(self, request, view, obj):
        # Quyền ĐỌC (GET) luôn được cho phép
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Quyền VIẾT (PUT, PATCH) chỉ được cho phép nếu
        # user của BÀI ĐĂNG (pet_post) = user đang gửi request
        return obj.pet_post.user == request.user