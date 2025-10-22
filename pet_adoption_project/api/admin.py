# api/admin.py
from django.contrib import admin
from .models import PetPosting, AdoptionRequest, Message, Profile, Profile, Favorite , Report, AdoptionHistory, Review, Notification

# Đăng ký model PetPosting với trang admin
@admin.register(PetPosting)
class PetPostingAdmin(admin.ModelAdmin):
    # Hiển thị các cột này trong danh sách
    list_display = ('pet_name', 'pet_type', 'status', 'user', 'created_at')

    # Thêm bộ lọc bên cạnh
    list_filter = ('status', 'pet_type', 'created_at')

    # Cho phép tìm kiếm
    search_fields = ('pet_name', 'user__username')

    # Cho phép chỉnh sửa 'status' ngay từ list
    list_editable = ('status',)

# <<< THÊM CLASS NÀY VÀO >>>
@admin.register(AdoptionRequest)
class AdoptionRequestAdmin(admin.ModelAdmin):
    list_display = ('pet_post', 'adopter', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('pet_post__pet_name', 'adopter__username')

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city')
    search_fields = ('user__username', 'phone', 'city')

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'pet_post', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'pet_post__pet_name')

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('reporter', 'content_type', 'content_id', 'reason', 'status', 'created_at')
    list_filter = ('status', 'reason', 'content_type', 'created_at')
    search_fields = ('reporter__username', 'reported_user__username', 'description')
    list_editable = ('status',) # Cho phép sửa status nhanh
    readonly_fields = ('reporter', 'reported_user', 'content_type', 'content_id', 'reason', 'description', 'created_at', 'updated_at') # Không cho sửa các trường này qua Admin

    # Chỉ hiện các trường cần thiết khi xem/sửa
    fieldsets = (
        (None, {'fields': ('reporter', 'reported_user', 'content_type', 'content_id', 'reason', 'description')}),
        ('Admin Action', {'fields': ('status',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )

@admin.register(AdoptionHistory)
class AdoptionHistoryAdmin(admin.ModelAdmin):
    list_display = ('adopter', 'giver', 'pet_name_snapshot', 'adoption_date')
    list_filter = ('adoption_date',)
    search_fields = ('adopter__username', 'giver__username', 'pet_name_snapshot')
    readonly_fields = ('adopter', 'giver', 'pet_post', 'adoption_date',
                       'pet_name_snapshot', 'pet_type_snapshot', 'created_at')
    
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('reviewer', 'reviewed_user', 'rating', 'adoption_history', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('reviewer__username', 'reviewed_user__username', 'comment')
    readonly_fields = ('reviewer', 'reviewed_user', 'adoption_history', 'rating', 'comment', 'created_at') # Admin chỉ xem, không sửa

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'message', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('recipient__username', 'message')
    readonly_fields = ('recipient', 'message', 'created_at', 'related_url')
    list_editable = ('is_read',)