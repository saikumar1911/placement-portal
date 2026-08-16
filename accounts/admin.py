from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth import get_user_model
from .models import User, StudentProfile

# Get the custom User model
User = get_user_model()

class CustomUserAdmin(UserAdmin):
    """Custom admin for User model"""
    list_display = ['id', 'username', 'email', 'is_student', 'is_staff', 'is_superuser', 'date_joined']
    list_filter = ['is_student', 'is_staff', 'is_superuser', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-date_joined']
    
    # Add custom fields to admin
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('is_student', 'is_admin', 'phone_number')}),
    )
    
    # Add custom fields to add user form
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Custom Fields', {'fields': ('is_student', 'is_admin', 'phone_number')}),
    )

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    """Admin for StudentProfile model"""
    list_display = ['id', 'user', 'roll_number', 'branch', 'year', 'created_at']
    list_filter = ['branch', 'year']
    search_fields = ['user__username', 'user__email', 'roll_number']
    raw_id_fields = ['user']
    ordering = ['-created_at']

# Unregister default User admin and register custom one
try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass
admin.site.register(User, CustomUserAdmin)