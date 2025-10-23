# api/serializers.py
from rest_framework import serializers
from .models import PetPosting, Favorite, Report, AdoptionHistory, Review, Notification, PetImage, Conversation, Message
from django.contrib.auth.models import User
from rest_framework.validators import UniqueValidator
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    """Serializer an toàn để hiển thị thông tin User."""
    class Meta:
        model = User
        fields = ('id', 'username', 'email')

class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all(), message="Một tài khoản với email này đã tồn tại.")]
    )
    password = serializers.CharField(write_only=True, required=True, min_length=8)
    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'email')
    def create(self, validated_data):
        user = User.objects.create_user(
            validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        user.is_active = False 
        user.save(update_fields=['is_active'])
        return user
    

class PetImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetImage
        fields = ['id', 'image']

# --- Serializer cho Bài đăng (CẬP NHẬT) ---
class PetPostingSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    images = PetImageSerializer(many=True, read_only=True)
    images_upload = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = PetPosting
        # <<< THÊM CÁC TRƯỜNG MỚI VÀO 'fields' >>>
        fields = [
            'id', 'user', 'pet_name', 'pet_type', 'pet_breed',
            'age', 'gender', 'description', 'status', 'created_at',
            'images', 'images_upload',
            'color', 'weight', 'health_status', 'vaccination_status' # <-- MỚI
        ]

    def create(self, validated_data):
        images_data = validated_data.pop('images_upload', [])
        pet_post = PetPosting.objects.create(**validated_data)
        for image_file in images_data:
            PetImage.objects.create(pet_post=pet_post, image=image_file)
        return pet_post

# api/serializers.py
# (Giữ nguyên các import và class UserSerializer, PetPostingSerializer ở trên)
from django.contrib.auth import get_user_model

User = get_user_model() # Lấy model User mặc định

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


class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    # (receiver và pet_post đã bị xóa khỏi model)

    class Meta:
        model = Message
        fields = [
            'id', 'conversation', 'sender', 
            'content', 'timestamp', 'is_read'
        ]
        read_only_fields = ('conversation', 'sender')


# <<< THÊM SERIALIZER NÀY >>>
class ConversationSerializer(serializers.ModelSerializer):
    """
    Serializer cho danh sách các cuộc hội thoại (ChatMenu).
    """
    other_participants = serializers.SerializerMethodField()
    latest_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ['id', 'other_participants', 'latest_message', 'unread_count', 'updated_at']

    def get_other_participants(self, obj):
        request_user = self.context['request'].user
        other_users = obj.participants.exclude(id=request_user.id)
        # Trả về UserSerializer (an toàn, không lộ mật khẩu)
        return UserSerializer(other_users, many=True).data

    def get_latest_message(self, obj):
        latest = obj.messages.order_by('-timestamp').first()
        if latest:
            # Dùng MessageSerializer để trả về dữ liệu nhất quán
            return MessageSerializer(latest).data
        return None

    def get_unread_count(self, obj):
        # Đếm số tin nhắn chưa đọc GỬI CHO TÔI
        request_user = self.context['request'].user
        return obj.messages.filter(is_read=False).exclude(sender=request_user).count()

from .models import Profile

# ... (Các serializer cũ) ...

# <<< THÊM SERIALIZER MỚI NÀY VÀO >>>
class ProfileSerializer(serializers.ModelSerializer):
    # Lấy trường từ User model
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)
    date_joined = serializers.DateTimeField(source='user.date_joined', read_only=True)
    
    avatar_url = serializers.ImageField(read_only=True) # Đã có sẵn

    class Meta:
        model = Profile
        # <<< THÊM 'age' VÀ CÁC TRƯỜNG 'user' VÀO 'fields' >>>
        fields = [
            'username', 'email', 'first_name', 'last_name', 'date_joined',
            'phone', 'address', 'district', 'city', 'avatar_url',
            'age' # <-- MỚI
        ]


class ProfileUpdateSerializer(serializers.ModelSerializer):
    # Cho phép cập nhật cả trường của User
    first_name = serializers.CharField(source='user.first_name', required=False)
    last_name = serializers.CharField(source='user.last_name', required=False)

    class Meta:
        model = Profile
        # <<< THÊM 'age', 'first_name', 'last_name' VÀO 'fields' >>>
        fields = ['phone', 'address', 'district', 'city', 'age', 'first_name', 'last_name']
    
    def update(self, instance, validated_data):
        # Tách dữ liệu của User model ra
        user_data = validated_data.pop('user', {})
        first_name = user_data.get('first_name')
        last_name = user_data.get('last_name')

        # Cập nhật Profile instance
        super().update(instance, validated_data)

        # Cập nhật User instance
        user = instance.user
        if first_name is not None:
            user.first_name = first_name
        if last_name is not None:
            user.last_name = last_name
        user.save()

        return instance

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
    