from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User

class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active', 'is_superuser')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('username',)

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'role', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )

    fieldsets = (
        (None, {'fields': ('username', 'email', 'password', 'role')}),
        (_('Permissions'), {'fields': ('is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )

    def get_queryset(self, request):
        """Limit visible users in admin based on role."""
        qs = super().get_queryset(request)
        if request.user.role == 'staff':
            # Staff can only see themselves
            return qs.filter(id=request.user.id)
        elif request.user.role == 'manager':
            # Managers can see staff and customers, not admins
            return qs.exclude(role='admin')
        return qs  # admin sees all

    def has_change_permission(self, request, obj=None):
        """Limit editing based on role."""
        if obj and request.user.role == 'staff':
            return obj.id == request.user.id
        if obj and request.user.role == 'manager' and obj.role == 'admin':
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        """Limit deleting users."""
        if request.user.role != 'admin':
            return False
        return super().has_delete_permission(request, obj)

# Register the User model
admin.site.register(User, UserAdmin)