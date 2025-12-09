"""
管理员权限类
"""
from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """
    检查用户是否为管理员（is_staff=True 或 is_superuser=True）
    """
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            (request.user.is_staff or request.user.is_superuser)
        )


class IsSuperUser(permissions.BasePermission):
    """
    检查用户是否为超级管理员（is_superuser=True）
    """
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_superuser
        )

