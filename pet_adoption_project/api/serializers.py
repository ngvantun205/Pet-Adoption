# api/serializers.py
from rest_framework import serializers
from .models import PetPosting, Favorite, Report, AdoptionHistory, Review, Notification, PetImage
from django.contrib.auth.models import User
from rest_framework.validators import UniqueValidator # <<< THÊM IMPORT NÀY

# Serializer để lấy thông tin cơ bản của User
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

# Serializer cho PetPosting
# api/serializers.py

class PetImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetImage
        fields = ['id', 'image', 'pet_post'] # 'image' sẽ là URL đầy đủ
        read_only_fields = ('pet_post',)


class PetPostingSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    # <<< THAY THẾ DÒNG 'image' CŨ BẰNG 2 DÒNG NÀY >>>
    # 1. Để ĐỌC danh sách ảnh (GET)
    images = PetImageSerializer(many=True, read_only=True)
    # 2. Để GHI (upload) ảnh (POST)
    images_upload = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False # Không bắt buộc khi tạo
    )

    class Meta:
        model = PetPosting
        # <<< SỬA LẠI 'fields' >>>
        fields = [
            'id', 'user', 'pet_name', 'pet_type', 'pet_breed',
            'age', 'gender', 'description', 'status', 'created_at',
            'images', 'images_upload' # Thêm 'images' và 'images_upload'
        ]
        # (Bỏ 'image' khỏi danh sách fields)

# api/serializers.py
# (Giữ nguyên các import và class UserSerializer, PetPostingSerializer ở trên)
from django.contrib.auth import get_user_model

User = get_user_model() # Lấy model User mặc định

class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer để đăng ký.
    Đảm bảo email là duy nhất.
    """
    
    # Định nghĩa lại trường email để thêm validator
    email = serializers.EmailField(
        required=True,
        # Báo lỗi nếu email đã tồn tại trong bảng User
        validators=[UniqueValidator(
            queryset=User.objects.all(), 
            message="Một tài khoản với email này đã tồn tại."
        )]
    )
    
    # Mật khẩu chỉ để ghi, không trả về
    password = serializers.CharField(write_only=True, required=True, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'email')
        # Bỏ extra_kwargs cho password vì đã định nghĩa ở trên

    def create(self, validated_data):
        # Dữ liệu đã được xác thực (validate) là duy nhất trước khi vào đây
        
        user = User.objects.create_user(
            validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        
        # Đặt là 'chưa kích hoạt' để chờ xác minh
        user.is_active = False 
        user.save(update_fields=['is_active'])
        return user
    
from .models import AdoptionRequest # <<< THÊM IMPORT NÀY

# <<< THÊM SERIALIZER MỚI NÀY VÀO >>>
class AdoptionRequestSerializer(serializers.ModelSerializer):
    # Dùng 'UserSerializer' đã tạo ở trên để hiển thị thông tin adopter
    adopter = UserSerializer(read_only=True)
    
    # Dùng 'PetPostingSerializer' đã tạo ở trên để hiển thị thông tin pet
    pet_post = PetPostingSerializer(read_only=True)

    # Thêm 2 trường này để chỉ nhận ID khi TẠO (POST)
    # Chúng ta không muốn client gửi cả object pet và user
    pet_post_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = AdoptionRequest
        fields = [
            'id', 'pet_post', 'adopter', 'reason', 'family_info', 
            'experience', 'status', 'created_at', 'pet_post_id'
        ]
        read_only_fields = ('adopter',)

# api/serializers.py
# (Giữ nguyên các import và Serializer cũ)
from .models import Message # <<< THÊM IMPORT NÀY

# <<< THÊM SERIALIZER MỚI NÀY VÀO >>>
class MessageSerializer(serializers.ModelSerializer):
    # Dùng 'UserSerializer' đã tạo để hiển thị thông tin sender
    sender = UserSerializer(read_only=True)
    
    class Meta:
        model = Message
        fields = ['id', 'sender', 'receiver', 'pet_post', 'content', 'timestamp']

# api/serializers.py
# (Thêm import này)
from .models import Profile

# ... (Các serializer cũ) ...

# <<< THÊM SERIALIZER MỚI NÀY VÀO >>>
class ProfileSerializer(serializers.ModelSerializer):
    # Lấy username và email từ User liên kết
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    # Hiển thị URL ảnh avatar
    avatar_url = serializers.ImageField(read_only=True)

    class Meta:
        model = Profile
        fields = ['username', 'email', 'phone', 'address', 'district', 'city', 'avatar_url']

# <<< THÊM SERIALIZER CHO VIỆC CẬP NHẬT >>>
# Serializer này chỉ chứa các trường người dùng CÓ THỂ cập nhật
class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ['phone', 'address', 'district', 'city'] # Không cho cập nhật username, email, avatar qua đây

# <<< THÊM SERIALIZER CHO VIỆC CẬP NHẬT AVATAR >>>
class AvatarUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ['avatar_url'] # Chỉ cho phép cập nhật avatar

class FavoriteSerializer(serializers.ModelSerializer):
    # Hiển thị thông tin chi tiết của bài đăng được yêu thích
    pet_post = PetPostingSerializer(read_only=True)
    # Chỉ nhận ID bài đăng khi tạo (POST)
    pet_post_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'user', 'pet_post', 'created_at', 'pet_post_id']
        # User sẽ được lấy tự động từ request
        read_only_fields = ('user',)

    # Ghi đè phương thức create để gán user tự động
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        # Lấy pet_post từ pet_post_id
        pet_post = PetPosting.objects.get(id=validated_data.pop('pet_post_id'))
        validated_data['pet_post'] = pet_post
        # Kiểm tra xem đã tồn tại chưa (để tránh lỗi unique_together)
        instance, created = Favorite.objects.get_or_create(**validated_data)
        return instance
    
class ReportSerializer(serializers.ModelSerializer):
    # Hiển thị thông tin người báo cáo
    reporter = UserSerializer(read_only=True)
    # Hiển thị thông tin người bị báo cáo (nếu có)
    reported_user = UserSerializer(read_only=True)

    class Meta:
        model = Report
        fields = [
            'id', 'reporter', 'content_type', 'content_id',
            'reported_user', 'reason', 'description',
            'status', 'created_at', 'updated_at'
        ]
        # Reporter sẽ được gán tự động
        # Status ban đầu luôn là 'pending'
        read_only_fields = ('reporter', 'status', 'updated_at')

# <<< THÊM SERIALIZER CHO ADMIN CẬP NHẬT >>>
class ReportUpdateSerializer(serializers.ModelSerializer):
     class Meta:
        model = Report
        # Admin chỉ được phép cập nhật status
        fields = ['status']

class AdoptionHistorySerializer(serializers.ModelSerializer):
    adopter = UserSerializer(read_only=True) 
    giver = UserSerializer(read_only=True)
    pet_post = PetPostingSerializer(read_only=True)

    class Meta:
        model = AdoptionHistory
        fields = [
            'id', 'adopter', 'giver', 'pet_post', 'adoption_date',
            'pet_name_snapshot', 'pet_type_snapshot', # 'image_snapshot_url',
            'notes', 'created_at', 'after_adoption_image'
        ]
        # Các trường này sẽ được tạo tự động khi Giver hoàn tất giao dịch
        read_only_fields = ('adopter', 'giver', 'pet_post', 'adoption_date',
                            'pet_name_snapshot', 'pet_type_snapshot') # 'image_snapshot_url'

class AdminUserManagementSerializer(serializers.ModelSerializer):
    # Lấy thêm thông tin từ Profile liên kết (nếu có)
    profile_phone = serializers.CharField(source='profile.phone', read_only=True)
    profile_city = serializers.CharField(source='profile.city', read_only=True)

    class Meta:
        model = User
        # Các trường Admin có thể xem
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'is_staff', # Có phải Admin không?
            'is_active', # <<< QUAN TRỌNG: Trạng thái tài khoản (True=Active, False=Blocked)
            'date_joined', # Ngày đăng ký
            'profile_phone', 'profile_city'
        ]
        # Các trường Admin có thể cập nhật
        read_only_fields = ('id', 'username', 'email', 'date_joined', 'profile_phone', 'profile_city')

class ReviewSerializer(serializers.ModelSerializer):
    # Hiển thị thông tin người viết đánh giá
    reviewer = UserSerializer(read_only=True)
    # Hiển thị thông tin người được đánh giá
    reviewed_user = UserSerializer(read_only=True)

    # Chỉ nhận ID của bản ghi lịch sử khi tạo
    adoption_history_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'adoption_history', 'reviewer', 'reviewed_user',
            'rating', 'comment', 'created_at', 'adoption_history_id'
        ]
        # Reviewer sẽ được gán tự động
        # Reviewed_user sẽ được suy ra từ adoption_history
        read_only_fields = ('reviewer', 'reviewed_user', 'adoption_history')

    def create(self, validated_data):
        reviewer = self.context['request'].user
        adoption_history_id = validated_data.pop('adoption_history_id')

        try:
            adoption_history = AdoptionHistory.objects.get(id=adoption_history_id)
        except AdoptionHistory.DoesNotExist:
            raise serializers.ValidationError("Adoption history not found.")

        # Xác định người được đánh giá (reviewed_user)
        # Nếu người viết là Adopter -> đánh giá Giver
        if reviewer == adoption_history.adopter:
            reviewed_user = adoption_history.giver
        # Nếu người viết là Giver -> đánh giá Adopter
        elif reviewer == adoption_history.giver:
            reviewed_user = adoption_history.adopter
        else:
            # Người lạ không được đánh giá
            raise serializers.ValidationError("You are not part of this adoption.")

        # Kiểm tra xem đã đánh giá chưa
        if Review.objects.filter(adoption_history=adoption_history, reviewer=reviewer).exists():
             raise serializers.ValidationError("You have already reviewed this adoption.")

        # Gán các giá trị và tạo bản ghi
        validated_data['reviewer'] = reviewer
        validated_data['reviewed_user'] = reviewed_user
        validated_data['adoption_history'] = adoption_history

        return Review.objects.create(**validated_data)
    
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'recipient', 'message', 'is_read', 'created_at', 'related_url']
        read_only_fields = ('recipient',) # Sẽ được gán tự động

class AdminPetPostingUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetPosting
        # Chỉ cho phép Admin cập nhật trường 'status'
        fields = ['status']
        extra_kwargs = {
            'status': {'required': True}
        }

class AdoptionHistoryUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdoptionHistory
        # Chỉ cho phép Adopter cập nhật trường 'notes'
        fields = ['notes']
        extra_kwargs = {
            'notes': {'required': False, 'allow_blank': True} # Cho phép gửi notes rỗng
        }

class AdoptionHistoryImageUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdoptionHistory
        # Chỉ cho phép cập nhật trường ảnh
        fields = ['after_adoption_image']
        extra_kwargs = {
            'after_adoption_image': {'required': True} # Bắt buộc phải có file ảnh khi gọi API này
        }

class PublicProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    avatar_url = serializers.ImageField(read_only=True)
    # (Bạn có thể thêm điểm đánh giá trung bình ở đây sau)

    class Meta:
        model = Profile
        fields = ['username', 'avatar_url']

class EmailVerificationSerializer(serializers.Serializer):
    """
    Serializer để xác minh email bằng mã OTP.
    """
    email = serializers.EmailField(required=True)
    code = serializers.CharField(required=True, max_length=6, min_length=6)

class PasswordResetRequestSerializer(serializers.Serializer):
    """
    Serializer để yêu cầu reset mật khẩu.
    Chỉ cần trường email.
    """
    email = serializers.EmailField(required=True)
    # Đảm bảo email này đã được kích hoạt
    def validate_email(self, value):
        if not User.objects.filter(email=value, is_active=True).exists():
            raise serializers.ValidationError("Không tìm thấy tài khoản nào đã kích hoạt với email này.")
        return value

class PasswordResetConfirmSerializer(serializers.Serializer):
    """
    Serializer để xác nhận mật khẩu mới BẰNG MÃ OTP.
    """
    email = serializers.EmailField(required=True)
    code = serializers.CharField(required=True, max_length=6, min_length=6)
    new_password1 = serializers.CharField(required=True, write_only=True, min_length=8)
    new_password2 = serializers.CharField(required=True, write_only=True)

    def validate(self, data):
        if data['new_password1'] != data['new_password2']:
            raise serializers.ValidationError({"password_mismatch": "Mật khẩu không khớp."})
        return data
    