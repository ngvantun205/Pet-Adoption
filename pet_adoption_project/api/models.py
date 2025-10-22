# api/models.py
from django.db import models
from django.contrib.auth.models import User # Sử dụng User mặc định của Django
from django.utils import timezone
from datetime import timedelta
from django.db import models
from django.contrib.auth.models import User

class PetPosting(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Đực'), 
        ('Female', 'Cái')
    ]
    STATUS_CHOICES = [
        ('pending', 'Chờ duyệt'),
        ('approved', 'Đã duyệt'), 
        ('completed', 'Đã tìm được chủ'),
    ]
    # --- Các trường của bạn ---
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pet_name = models.CharField(max_length=100)
    pet_type = models.CharField(max_length=50)
    pet_breed = models.CharField(max_length=100, blank=True)
    age = models.PositiveIntegerField()
    
    # Dòng này bây giờ sẽ hoạt động
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES) 
    
    description = models.TextField()
    # image = models.ImageField(upload_to='pet_images/', blank=True, null=True)

    # Dòng này bây giờ sẽ hoạt động
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.pet_name} ({self.pet_type})"

    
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
    
class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    
    # Gắn tin nhắn vào 1 bài đăng cụ thể (giúp nhóm chat)
    pet_post = models.ForeignKey(PetPosting, on_delete=models.CASCADE, related_name='messages')
    
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"From {self.sender.username} to {self.receiver.username}: {self.content[:20]}"
    
    class Meta:
        ordering = ['timestamp'] # Sắp xếp tin nhắn theo thời gian

from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)
    district = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    avatar_url = models.ImageField(upload_to='avatars/', blank=True, null=True) 
    verification_code = models.CharField(max_length=6, blank=True, null=True)
    verification_expiry = models.DateTimeField(blank=True, null=True)
    password_reset_code = models.CharField(max_length=6, blank=True, null=True)
    password_reset_expiry = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def is_verification_code_expired(self):
        if not self.verification_expiry:
            return True
        return timezone.now() > self.verification_expiry
    
    def is_password_reset_code_expired(self):
        if not self.password_reset_expiry:
            return True
        return timezone.now() > self.password_reset_expiry


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

# Tự động lưu Profile khi User được lưu
@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.profile.save()
    except Profile.DoesNotExist:
        # Tạo profile nếu chưa tồn tại (cho các user đã có từ trước)
         Profile.objects.create(user=instance)

# api/models.py
# ... (Các model cũ) ...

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

# api/models.py
# ... (Các model cũ) ...

# <<< THÊM MODEL MỚI NÀY VÀO >>>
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
    
# api/models.py
# ... (Các model cũ) ...

# <<< THÊM MODEL MỚI NÀY VÀO >>>
class AdoptionHistory(models.Model):
    # Bài đăng gốc (Dùng SET_NULL để giữ lại lịch sử ngay cả khi bài đăng bị xóa)
    pet_post = models.ForeignKey(PetPosting, on_delete=models.SET_NULL, null=True, related_name='adoption_records')

    # Người nhận nuôi
    adopter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='adoption_history')

    # Người cho nuôi (Lưu lại để tham khảo)
    giver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='given_history')

    # Ngày nhận nuôi (Sẽ được set khi Giver chấp nhận và hoàn tất)
    adoption_date = models.DateTimeField()

    # Lưu lại một số thông tin cơ bản của thú cưng tại thời điểm nhận nuôi
    # phòng trường hợp bài đăng gốc bị xóa hoặc thay đổi
    pet_name_snapshot = models.CharField(max_length=100)
    pet_type_snapshot = models.CharField(max_length=50)
    # image_snapshot_url = models.CharField(max_length=255, blank=True, null=True) # Lưu URL ảnh lúc đó

    notes = models.TextField(blank=True) # Ghi chú thêm (ví dụ: tình trạng lúc giao nhận)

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

    # Bản ghi lịch sử liên quan (để biết ai nhận nuôi ai)
    adoption_history = models.ForeignKey(AdoptionHistory, on_delete=models.CASCADE, related_name='reviews')

    # Người viết đánh giá (có thể là Giver hoặc Adopter)
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_reviews')

    # Người được đánh giá (có thể là Giver hoặc Adopter)
    reviewed_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_reviews')

    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES) # Số sao (1-5)
    comment = models.TextField(blank=True) # Nhận xét (tùy chọn)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Đảm bảo mỗi người chỉ đánh giá 1 lần cho 1 cuộc nhận nuôi
        # Ví dụ: Giver chỉ đánh giá Adopter 1 lần cho vụ đó
        unique_together = ('adoption_history', 'reviewer')
        ordering = ['-created_at']

    def __str__(self):
        return f"Review by {self.reviewer.username} for {self.reviewed_user.username} ({self.rating} stars)"

class Notification(models.Model):
    # Người nhận thông báo
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')

    # Nội dung thông báo
    message = models.TextField()

    # Trạng thái (đã đọc hay chưa)
    is_read = models.BooleanField(default=False)

    # Thời gian tạo
    created_at = models.DateTimeField(auto_now_add=True)

    # (Tùy chọn) Liên kết đến đối tượng liên quan (ví dụ: AdoptionRequest)
    # from django.contrib.contenttypes.fields import GenericForeignKey
    # from django.contrib.contenttypes.models import ContentType
    # content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    # object_id = models.PositiveIntegerField(null=True, blank=True)
    # content_object = GenericForeignKey('content_type', 'object_id')

    # Link URL để điều hướng khi click (đơn giản hơn GenericForeignKey)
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