# api/models.py
from django.db import models
from django.contrib.auth.models import User # Sử dụng User mặc định của Django
from django.utils import timezone
from datetime import timedelta
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)
    district = models.CharField(max_length=100, blank=True) # (Thêm từ bước 201)
    city = models.CharField(max_length=100, blank=True)
    avatar_url = models.ImageField(upload_to='avatars/', null=True, blank=True)
    
    # <<< TRƯỜNG MỚI CHO USER >>>
    age = models.PositiveIntegerField(null=True, blank=True)

    # Trường cho Xác minh Email
    verification_code = models.CharField(max_length=6, blank=True, null=True)
    verification_expiry = models.DateTimeField(blank=True, null=True)
    
    # Trường cho Reset Mật khẩu
    password_reset_code = models.CharField(max_length=6, blank=True, null=True)
    password_reset_expiry = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def is_verification_code_expired(self):
        if not self.verification_expiry: return True
        return timezone.now() > self.verification_expiry

    def is_password_reset_code_expired(self):
        if not self.password_reset_expiry: return True
        return timezone.now() > self.password_reset_expiry

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()

# --- Model PetPosting (Cập nhật) ---

class PetPosting(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Chờ duyệt'),
        ('approved', 'Đã duyệt'),
        ('rejected', 'Bị từ chối'),
        ('completed', 'Đã nhận nuôi'),
    ]
    GENDER_CHOICES = [('Male', 'Đực'), ('Female', 'Cái')]
    
    # <<< THÊM LỰA CHỌN MỚI CHO TIÊM PHÒNG >>>
    VACCINATION_CHOICES = [
        ('none', 'Chưa tiêm phòng'),
        ('partial', 'Đã tiêm 1 mũi'),
        ('full', 'Đã tiêm phòng đầy đủ'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pet_postings')
    pet_name = models.CharField(max_length=100)
    pet_type = models.CharField(max_length=50, default='Chó')
    pet_breed = models.CharField(max_length=100, blank=True)
    age = models.PositiveIntegerField(default=1)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Male')
    description = models.TextField()
    
    # <<< THÊM CÁC TRƯỜNG MỚI CHO PET >>>
    color = models.CharField(max_length=100, blank=True, help_text="Màu sắc")
    weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Cân nặng (kg)")
    health_status = models.TextField(blank=True, default="Khỏe mạnh", help_text="Tình trạng sức khỏe chung")
    vaccination_status = models.CharField(
        max_length=50, 
        choices=VACCINATION_CHOICES, 
        default='none'
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.pet_name} ({self.pet_type})"
    
    class Meta:
        ordering = ['-created_at']

    
class AdoptionRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Chờ duyệt'),
        ('accepted', 'Đã chấp nhận'),
        ('rejected', 'Đã từ chối'),
    ]

    # Bài đăng thú cưng được yêu cầu
    pet_post = models.ForeignKey(PetPosting, on_delete=models.CASCADE, related_name='requests')
    
    # Người gửi yêu cầu (Adopter)
    adopter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_requests')
    
    # Thông tin từ BA (US-011)
    reason = models.TextField()
    family_info = models.TextField()
    experience = models.TextField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Request for {self.pet_post.pet_name} by {self.adopter.username}"
    

class Conversation(models.Model):
    """
    Đại diện cho một cuộc hội thoại (phòng chat) giữa 2 hoặc nhiều người.
    """
    participants = models.ManyToManyField(User, related_name='conversations')
    original_pet_post = models.ForeignKey(
        PetPosting, 
        on_delete=models.SET_NULL, # Không xóa chat khi bài đăng bị xóa
        null=True, 
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True) # Dùng để sắp xếp

    def __str__(self):
        return f"Conversation {self.id}"

# <<< SỬA LẠI HOÀN TOÀN MODEL NÀY >>>
class Message(models.Model):
    """
    Một tin nhắn duy nhất, thuộc về một Cuộc hội thoại (Conversation).
    """
    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='messages'
    )
    sender = models.ForeignKey(
        User, 
        related_name='sent_messages', 
        on_delete=models.CASCADE
    )
    
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['timestamp'] # Sắp xếp từ cũ nhất -> mới nhất

    def __str__(self):
        return f"Message from {self.sender} in convo {self.conversation.id}"


# <<< THÊM MODEL MỚI NÀY VÀO >>>
class Favorite(models.Model):
    # Người dùng yêu thích
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    # Bài đăng được yêu thích
    pet_post = models.ForeignKey(PetPosting, on_delete=models.CASCADE, related_name='favorited_by')
    # Thời gian thêm vào yêu thích
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Đảm bảo mỗi user chỉ yêu thích một bài đăng một lần
        unique_together = ('user', 'pet_post')
        ordering = ['-created_at'] # Sắp xếp theo mới nhất

    def __str__(self):
        return f"{self.user.username} likes {self.pet_post.pet_name}"


class Report(models.Model):
    REASON_CHOICES = [
        ('spam', 'Spam'),
        ('inappropriate', 'Nội dung không phù hợp'),
        ('scam', 'Lừa đảo'),
        ('abuse', 'Ngược đãi/Hành hạ'),
        ('other', 'Khác'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Chờ xử lý'),
        ('investigating', 'Đang điều tra'),
        ('resolved', 'Đã giải quyết'),
        ('dismissed', 'Bỏ qua'),
    ]
    CONTENT_TYPE_CHOICES = [
        ('post', 'Bài đăng'),
        ('user', 'Người dùng'),
        # ('message', 'Tin nhắn'), # Có thể thêm sau nếu cần
    ]

    # Người gửi báo cáo
    reporter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='sent_reports')

    # Loại nội dung bị báo cáo (Bài đăng hay Người dùng)
    content_type = models.CharField(max_length=10, choices=CONTENT_TYPE_CHOICES)

    # ID của nội dung bị báo cáo (Linh hoạt hơn dùng khóa ngoại trực tiếp)
    content_id = models.PositiveIntegerField() 

    # Người dùng bị báo cáo (Có thể null nếu báo cáo bài đăng ẩn danh)
    reported_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='received_reports')

    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    description = models.TextField(blank=True) # Mô tả chi tiết (tùy chọn)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True) # Thời gian xử lý

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Report by {self.reporter.username or 'Deleted User'} about {self.content_type} ID {self.content_id}"

class AdoptionHistory(models.Model):
    pet_post = models.ForeignKey(PetPosting, on_delete=models.SET_NULL, null=True, related_name='adoption_records')

    adopter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='adoption_history')

    giver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='given_history')

    adoption_date = models.DateTimeField()

    pet_name_snapshot = models.CharField(max_length=100)
    pet_type_snapshot = models.CharField(max_length=50)

    notes = models.TextField(blank=True)

    after_adoption_image = models.ImageField(upload_to='adoption_history_images/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-adoption_date']

    def __str__(self):
        return f"{self.adopter.username} adopted {self.pet_name_snapshot or 'a pet'} on {self.adoption_date.strftime('%Y-%m-%d')}"
    

class Review(models.Model):
    RATING_CHOICES = [
        (1, '1 sao - Rất tệ'),
        (2, '2 sao - Tệ'),
        (3, '3 sao - Bình thường'),
        (4, '4 sao - Tốt'),
        (5, '5 sao - Rất tốt'),
    ]

    adoption_history = models.ForeignKey(AdoptionHistory, on_delete=models.CASCADE, related_name='reviews')

    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_reviews')

    reviewed_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_reviews')

    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES) # Số sao (1-5)
    comment = models.TextField(blank=True) # Nhận xét (tùy chọn)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('adoption_history', 'reviewer')
        ordering = ['-created_at']

    def __str__(self):
        return f"Review by {self.reviewer.username} for {self.reviewed_user.username} ({self.rating} stars)"

class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    related_url = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        ordering = ['-created_at'] # Sắp xếp theo mới nhất

    def __str__(self):
        return f"Notification for {self.recipient.username}: {self.message[:30]}"
    
class PetImage(models.Model):
    """
    Model để lưu nhiều ảnh cho một bài đăng
    """
    pet_post = models.ForeignKey(PetPosting, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='pet_images/', blank=False, null=False) # Ảnh là bắt buộc

    def __str__(self):
        return f"Image for {self.pet_post.pet_name} (ID: {self.id})"