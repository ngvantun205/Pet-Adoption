# api/views.py

# --- Imports: Python & Django Core ---
from datetime import datetime, timedelta
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.db.models import Count, Max, Q, F, Subquery, OuterRef, Case, When
from .models import Conversation, Message
from .serializers import ConversationSerializer
from django.db.models import Prefetch

import random
from .serializers import EmailVerificationSerializer 
from rest_framework.views import APIView 
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings # Cần import settings
from .serializers import PasswordResetRequestSerializer, PasswordResetConfirmSerializer
from .serializers import PetImageSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

# --- Imports: Third-Party Libraries ---
from rest_framework import generics, permissions, status, serializers
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAdminUser, IsAuthenticated
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.parsers import MultiPartParser, FormParser
from django_filters.rest_framework import DjangoFilterBackend
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings # Cần import settings
from rest_framework.views import APIView # Cần import APIView

# --- Imports: Local Application ---
from .models import (
    PetPosting, AdoptionRequest, AdoptionHistory, Profile,
    Favorite, Report, Review, Notification, Message, PetImage
)
from .serializers import (
    PetPostingSerializer, RegisterSerializer, AdoptionRequestSerializer,
    ProfileSerializer, ProfileUpdateSerializer, AvatarUpdateSerializer,
    FavoriteSerializer, ReportSerializer, ReportUpdateSerializer,
    AdoptionHistorySerializer, AdminUserManagementSerializer,
    ReviewSerializer, NotificationSerializer, MessageSerializer,
    AdminPetPostingUpdateSerializer, AdoptionHistoryUpdateSerializer,
    AdoptionHistoryImageUpdateSerializer, PublicProfileSerializer
)
from .permissions import IsOwnerOrReadOnly, IsPetPostOwner
from .filters import PetPostingFilter

# --- Lấy Model User ---
User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 1. Tạo user nhưng KHÔNG KÍCH HOẠT
        user = serializer.save()
        user.is_active = False # << QUAN TRỌNG
        user.save(update_fields=['is_active'])

        # 2. Tạo mã OTP và thời gian hết hạn (ví dụ: 10 phút)
        code = str(random.randint(100000, 999999))
        expiry_time = timezone.now() + timedelta(minutes=10)

        # 3. Lưu mã vào profile của user
        # (Signal đã tự động tạo profile)
        user.profile.verification_code = code
        user.profile.verification_expiry = expiry_time
        user.profile.save(update_fields=['verification_code', 'verification_expiry'])

        # 4. Gửi email (qua console)
        subject = "Mã xác minh Pet Adoption"
        message = f"""
        Chào {user.username},

        Mã xác minh của bạn là: {code}

        Mã này sẽ hết hạn trong 10 phút.
        """

        try:
            send_mail(
                subject, message,
                settings.EMAIL_HOST_USER, 
                [user.email],
                fail_silently=False,
            )
            print(f"--- ĐÃ GỬI EMAIL (MÃ: {code}) ĐẾN {user.email} ---")
        except Exception as e:
            print(f"LỖI GỬI EMAIL XÁC MINH: {e}")

        headers = self.get_success_headers(serializer.data)
        # Trả về 201, không trả về mã code
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

class CustomLoginView(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data,
                                           context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        
        # SỬA LẠI RESPONSE Ở ĐÂY
        return Response({
            'token': token.key,
            'user_id': user.pk,
            'username': user.username,
            'email': user.email,
            'is_staff': user.is_staff  # <<< THÊM DÒNG NÀY
        })

class MyProfileView(generics.RetrieveAPIView):
    """ 5. API để XEM hồ sơ của chính mình (GET /api/users/profile/) """
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.profile

class MyProfileUpdateView(generics.UpdateAPIView):
    """ 6. API để CẬP NHẬT hồ sơ của chính mình (PUT/PATCH /api/users/profile/) """
    serializer_class = ProfileUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.profile

class MyAvatarUpdateView(generics.UpdateAPIView):
    """ 7. API để CẬP NHẬT ảnh đại diện (POST /api/users/avatar/) """
    serializer_class = AvatarUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    def get_object(self):
        return self.request.user.profile

    def perform_update(self, serializer):
       serializer.save(avatar_url=self.request.data.get('avatar_url'))


class PetPostingListCreate(generics.ListCreateAPIView):
    queryset = PetPosting.objects.filter(status='approved').order_by('-created_at')
    serializer_class = PetPostingSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    parser_classes = (MultiPartParser, FormParser)
    filterset_class = PetPostingFilter
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class PetPostingDetail(generics.RetrieveUpdateDestroyAPIView):
    """ View để xem chi tiết (GET), cập nhật (PUT), xóa (DELETE) một bài đăng """
    queryset = PetPosting.objects.all()
    serializer_class = PetPostingSerializer
    permission_classes = [IsOwnerOrReadOnly] 


class AdoptionRequestCreateView(generics.CreateAPIView):
    """ 1. API để Adopter TẠO một yêu cầu nhận nuôi (US-011) """
    queryset = AdoptionRequest.objects.all()
    serializer_class = AdoptionRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        # (Giả sử serializer có 'pet_post_id' là write_only=True)
        pet_post_id = serializer.validated_data.get('pet_post_id')
        try:
            pet_post = PetPosting.objects.get(id=pet_post_id)
            if pet_post.status != 'approved':
                 raise serializers.ValidationError({"detail": "Pet is not available for adoption."})
            serializer.save(adopter=self.request.user, pet_post=pet_post)
        except PetPosting.DoesNotExist:
            raise serializers.ValidationError({"detail": "Pet posting not found."})


class MyReceivedRequestsView(generics.ListAPIView):
    """ 2. API để Giver XEM danh sách yêu cầu gửi đến thú cưng CỦA MÌNH (US-006) """
    serializer_class = AdoptionRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return AdoptionRequest.objects.filter(pet_post__user=user).order_by('-created_at')

class MySentRequestsView(generics.ListAPIView):
    """ 3. API để Adopter XEM danh sách yêu cầu MÌNH ĐÃ GỬI (US-012) """
    serializer_class = AdoptionRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return AdoptionRequest.objects.filter(adopter=user).order_by('-created_at')

class AdoptionRequestUpdateView(generics.RetrieveUpdateAPIView):
    """ 4. API để Giver CHẤP NHẬN / TỪ CHỐI một yêu cầu (US-006) """
    queryset = AdoptionRequest.objects.all()
    serializer_class = AdoptionRequestSerializer
    permission_classes = [IsPetPostOwner]
    http_method_names = ['get', 'patch', 'put', 'head', 'options']

    def perform_update(self, serializer):
        instance = serializer.save() 
        adopter = instance.adopter
        pet_post = instance.pet_post
        giver = pet_post.user 

        notification_message = ""
        related_url = f"/requests/{instance.id}/"

        if instance.status == 'accepted':
            pet_post.status = 'completed'
            pet_post.save()
            AdoptionHistory.objects.get_or_create( # Dùng get_or_create để tránh trùng lặp
                pet_post=pet_post,
                defaults={
                    'adopter': adopter,
                    'giver': giver,
                    'adoption_date': timezone.now(),
                    'pet_name_snapshot': pet_post.pet_name,
                    'pet_type_snapshot': pet_post.pet_type,
                }
            )
            notification_message = f"Yêu cầu nhận nuôi '{pet_post.pet_name}' của bạn đã được chấp nhận bởi {giver.username}."

        elif instance.status == 'rejected':
            notification_message = f"Rất tiếc, yêu cầu nhận nuôi '{pet_post.pet_name}' của bạn đã bị từ chối bởi {giver.username}."

        # Gửi thông báo nếu có
        if notification_message:
            notification = Notification.objects.create(
                recipient=adopter,
                message=notification_message,
                related_url=related_url
            )
            notification_data = NotificationSerializer(notification).data
            channel_layer = get_channel_layer()
            group_name = f'notifications_{adopter.id}'
            
            try:
                async_to_sync(channel_layer.group_send)(
                    group_name,
                    {
                        'type': 'send_notification',
                        'notification': notification_data
                    }
                )
            except Exception as e:
                print(f"LỖI KHI GỬI WEBSOCKET thông báo: {e}") # Giữ lại log lỗi


class FavoriteListCreateView(generics.ListCreateAPIView):
    """ 8. API để TẠO (POST) và XEM (GET) danh sách yêu thích """
    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        # Kiểm tra trùng lặp trước khi serialize
        user=request.user
        pet_post_id = request.data.get('pet_post_id')
        if Favorite.objects.filter(user=user, pet_post_id=pet_post_id).exists():
            return Response({"detail": "Already in favorites."}, status=status.HTTP_400_BAD_REQUEST)
        
        # Nếu không trùng, tiếp tục flow create
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
       # Serializer nên được thiết kế để tự lấy user từ context
       # (Giả sử serializer đã làm vậy)
       serializer.save() 

class FavoriteDestroyView(generics.DestroyAPIView):
    """ 9. API để XÓA một favorite (Hủy yêu thích) """
    queryset = Favorite.objects.all()
    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # User chỉ xóa được favorite của chính mình
        return Favorite.objects.filter(user=self.request.user)

class ReviewCreateView(generics.CreateAPIView):
    """ 17. API để TẠO một đánh giá (Giver hoặc Adopter) """
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_context(self):
        # Truyền request vào context để serializer biết ai là reviewer
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

class UserReceivedReviewsListView(generics.ListAPIView):
    """ 18. API để XEM các đánh giá mà MỘT USER cụ thể đã NHẬN """
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny] # Thông tin công khai

    def get_queryset(self):
        user_id = self.kwargs['user_id']
        return Review.objects.filter(reviewed_user_id=user_id)

class MyAdoptionHistoryView(generics.ListAPIView):
    """ 13. API để Adopter XEM Lịch sử nhận nuôi của mình (US-014) """
    serializer_class = AdoptionHistorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return AdoptionHistory.objects.filter(adopter=self.request.user)

class AdoptionHistoryUpdateView(generics.UpdateAPIView):
    """ 23. API để Adopter cập nhật GHI CHÚ cho Lịch sử nhận nuôi """
    serializer_class = AdoptionHistoryUpdateSerializer # Chỉ cho cập nhật 'notes'
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['patch']

    def get_queryset(self):
        return AdoptionHistory.objects.filter(adopter=self.request.user)

class AdoptionHistoryImageUpdateView(generics.UpdateAPIView):
    """ 24. API để Adopter cập nhật ẢNH SAU KHI NHẬN NUÔI """
    queryset = AdoptionHistory.objects.all()
    serializer_class = AdoptionHistoryImageUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)
    http_method_names = ['patch', 'put']

    def get_queryset(self):
        return AdoptionHistory.objects.filter(adopter=self.request.user)

    def perform_update(self, serializer):
        serializer.save(after_adoption_image=self.request.data.get('after_adoption_image'))


# =========================================
# === VIEWS: Notification & Chat
# =========================================

class MyNotificationListView(generics.ListAPIView):
    """ 19. API để User lấy danh sách thông báo """
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Lấy tất cả, sắp xếp mới nhất trước
        return Notification.objects.filter(recipient=self.request.user).order_by('-created_at')

class MarkNotificationAsReadView(generics.UpdateAPIView):
    """ 20. API để User đánh dấu một thông báo là đã đọc """
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['patch']

    def get_queryset(self):
        # User chỉ sửa được notification của mình
        return Notification.objects.filter(recipient=self.request.user)

    def perform_update(self, serializer):
        is_read_value = self.request.data.get('is_read')
        if is_read_value is not True:
             raise serializers.ValidationError({"is_read": "Can only mark as read (true)."})
        serializer.save(is_read=True)

class ChatHistoryView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    # (Bạn có thể bật pagination class riêng ở đây nếu muốn page_size khác)
    # from rest_framework.pagination import PageNumberPagination
    # pagination_class = PageNumberPagination
    # PageNumberPagination.page_size = 50 

    def get_queryset(self):
        user = self.request.user
        # Lấy post_id từ URL kwargs (ví dụ: /api/chat/10/history/)
        pet_post_id = self.kwargs.get('pet_post_id')

        if not pet_post_id:
            # Trả về queryset rỗng nếu không có post_id
            return Message.objects.none()

        # Lọc các tin nhắn thuộc về bài đăng này VÀ
        # người dùng hiện tại là người gửi HOẶC người nhận
        queryset = Message.objects.filter(
            pet_post_id=pet_post_id
        ).filter(
            Q(sender=user) | Q(receiver=user)
        ).order_by('-timestamp') # Sắp xếp theo MỚI NHẤT TRƯỚC

        return queryset



class ReportCreateView(generics.CreateAPIView):
    """ 10. API để User TẠO một báo cáo (post hoặc user) """
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        content_type = serializer.validated_data.get('content_type')
        content_id = serializer.validated_data.get('content_id')
        reported_user = None
        try:
            if content_type == 'post':
                post = PetPosting.objects.get(id=content_id)
                reported_user = post.user
            elif content_type == 'user':
                reported_user = User.objects.get(id=content_id)
        except (PetPosting.DoesNotExist, User.DoesNotExist):
            pass 
        serializer.save(reporter=self.request.user, reported_user=reported_user)

class ReportListView(generics.ListAPIView):
    """ 11. API để Admin XEM danh sách tất cả báo cáo (US-017) """
    queryset = Report.objects.all().order_by('status', '-created_at')
    serializer_class = ReportSerializer
    permission_classes = [IsAdminUser]

class ReportUpdateView(generics.UpdateAPIView):
    """ 12. API để Admin CẬP NHẬT trạng thái một báo cáo (US-017) """
    queryset = Report.objects.all()
    serializer_class = ReportUpdateSerializer
    permission_classes = [IsAdminUser]
    http_method_names = ['patch', 'put']

# --- Admin: User Management ---

class AdminUserListView(generics.ListAPIView):
    """ 14. API để Admin XEM danh sách Users (US-016) """
    queryset = User.objects.all().order_by('-date_joined')
    serializer_class = AdminUserManagementSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active', 'is_staff']

class AdminUserDetailUpdateView(generics.RetrieveUpdateDestroyAPIView): # <<< Đổi tên (thêm Destroy) hoặc giữ nguyên
    queryset = User.objects.all()
    serializer_class = AdminUserManagementSerializer
    permission_classes = [IsAdminUser] # <<< Chỉ Admin
    
    # <<< SỬA DÒNG NÀY: THÊM 'delete' >>>
    http_method_names = ['get', 'patch', 'delete', 'head', 'options'] # Bỏ 'put' để an toàn

    # Ghi đè để đảm bảo chỉ cập nhật is_active
    def get_serializer(self, *args, **kwargs):
        kwargs['partial'] = True # Luôn cho phép partial update (PATCH)
        # Nếu là request PATCH, chỉ cho phép cập nhật is_active
        if self.request.method == 'PATCH':
            # Tạo một serializer tạm chỉ với trường is_active
            temp_serializer = serializers.Serializer(data=kwargs.get('data', {}))
            temp_serializer.is_valid(raise_exception=True)
            if set(temp_serializer.validated_data.keys()) - {'is_active'}:
                raise serializers.ValidationError("Only 'is_active' field can be updated.")
        return super().get_serializer(*args, **kwargs)

class AdminPetPostingUpdateView(generics.UpdateAPIView):
    """ 22. API để Admin duyệt (chấp nhận/từ chối) bài đăng """
    queryset = PetPosting.objects.all()
    serializer_class = AdminPetPostingUpdateSerializer
    permission_classes = [IsAdminUser]
    http_method_names = ['patch']

    def perform_update(self, serializer):
        new_status = self.request.data.get('status')
        if new_status not in ['approved', 'rejected']:
            raise serializers.ValidationError({"status": "Invalid status. Must be 'approved' or 'rejected'."})
        
        instance = serializer.save()
        
        # (Nâng cao) Gửi thông báo cho Giver
        if instance.user:
            message = ""
            if new_status == 'approved':
                message = f"Bài đăng '{instance.pet_name}' của bạn đã được duyệt."
            elif new_status == 'rejected':
                message = f"Rất tiếc, bài đăng '{instance.pet_name}' của bạn đã bị từ chối."
            
            if message:
                Notification.objects.create(
                    recipient=instance.user,
                    message=message,
                    related_url=f"/post/{instance.id}/" # (Tùy chỉnh URL)
                )
                # (Bạn cũng có thể gửi WebSocket tại đây nếu muốn)

# --- Admin: Dashboard ---

class AdminDashboardStatsView(APIView):
    """ 16. API để Admin xem Thống kê Dashboard (US-018) """
    permission_classes = [IsAdminUser]

    def get(self, request, *args, **kwargs):
        total_users = User.objects.count()
        total_posts = PetPosting.objects.count()
        pending_posts = PetPosting.objects.filter(status='pending').count()
        completed_posts = PetPosting.objects.filter(status='completed').count()
        total_requests = AdoptionRequest.objects.count()
        accepted_requests = AdoptionRequest.objects.filter(status='accepted').count()
        
        adoption_success_rate = (accepted_requests / total_requests * 100) if total_requests > 0 else 0
        
        thirty_days_ago = timezone.now() - timedelta(days=30)
        new_users_last_30_days = User.objects.filter(date_joined__gte=thirty_days_ago).count()
        
        pet_type_distribution = AdoptionHistory.objects.values('pet_type_snapshot') \
                                        .annotate(count=Count('pet_type_snapshot')) \
                                        .order_by('-count')

        stats = {
            'total_users': total_users,
            'total_posts': total_posts,
            'pending_posts': pending_posts,
            'completed_posts': completed_posts,
            'total_adoption_requests': total_requests,
            'accepted_adoption_requests': accepted_requests,
            'adoption_success_rate_percent': round(adoption_success_rate, 2),
            'new_users_last_30_days': new_users_last_30_days,
            'successful_adoption_pet_types': list(pet_type_distribution)
        }
        return Response(stats)
    
class PublicProfileDetailView(generics.RetrieveAPIView):
    queryset = Profile.objects.all() # Lấy profile dựa trên user_id
    serializer_class = PublicProfileSerializer
    permission_classes = [permissions.AllowAny] # Ai cũng xem được
    lookup_field = 'user_id' # Tìm kiếm bằng user_id

# 25. API để Admin xem các bài đăng CHỜ DUYỆT (US-015)
class AdminPendingPostListView(generics.ListAPIView):
    # Chỉ lấy bài 'pending', sắp xếp cũ nhất trước
    queryset = PetPosting.objects.filter(status='pending').order_by('created_at')
    serializer_class = PetPostingSerializer # Dùng lại serializer cũ
    permission_classes = [IsAdminUser] # Chỉ Admin
    # (Có thể thêm Pagination sau)

class AdminPostListView(generics.ListAPIView):
    queryset = PetPosting.objects.all().order_by('-created_at') # Lấy tất cả
    serializer_class = PetPostingSerializer
    permission_classes = [IsAdminUser] # Chỉ Admin
    
    filterset_class = PetPostingFilter 


# 27. API để Admin XÓA bất kỳ bài đăng nào
class AdminPostDetailView(generics.DestroyAPIView):
    queryset = PetPosting.objects.all()
    serializer_class = PetPostingSerializer
    permission_classes = [IsAdminUser] # Chỉ Admin
    # Chỉ cho phép DELETE, không cho phép GET/PUT/PATCH (vì đã có ở public)
    http_method_names = ['delete', 'head', 'options']

# 28. API để xử lý link xác minh email
# api/views.py
# (Các import giữ nguyên)

class EmailVerificationView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = EmailVerificationSerializer # Dùng serializer mới

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        code = serializer.validated_data['code']

        user = User.objects.filter(email=email, is_active=False).order_by('-date_joined').first()

        if user is None:
            # ... (code xử lý lỗi giữ nguyên)
            if User.objects.filter(email=email, is_active=True).exists():
                return Response({"detail": "Tài khoản này đã được kích hoạt từ trước."}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({"detail": "Email không tồn tại hoặc đã xảy ra lỗi."}, status=status.HTTP_400_BAD_REQUEST)

        # ... (Code kiểm tra mã và hết hạn giữ nguyên) ...
        if user.profile.verification_code != code:
             return Response({"detail": "Mã xác minh không đúng."}, status=status.HTTP_400_BAD_REQUEST)
        if user.profile.is_verification_code_expired():
            return Response({"detail": "Mã đã hết hạn. Vui lòng yêu cầu mã mới."}, status=status.HTTP_400_BAD_REQUEST)

        # --- Thành công ---
        user.is_active = True
        user.save(update_fields=['is_active'])
        
        user.profile.verification_code = None
        user.profile.verification_expiry = None
        user.profile.save(update_fields=['verification_code', 'verification_expiry'])
        
        return Response({"detail": "Xác minh email thành công! Bạn có thể đăng nhập."}, status=status.HTTP_200_OK)
    
# 29. API để yêu cầu Link Reset Mật khẩu (Gửi Email)
class PasswordResetRequestView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = PasswordResetRequestSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']

        # Serializer đã kiểm tra user tồn tại và active
        user = User.objects.get(email=email, is_active=True)

        # 1. Tạo mã OTP và thời gian hết hạn (ví dụ: 10 phút)
        code = str(random.randint(100000, 999999))
        expiry_time = timezone.now() + timedelta(minutes=10)

        # 2. Lưu mã vào trường MỚI
        user.profile.password_reset_code = code
        user.profile.password_reset_expiry = expiry_time
        user.profile.save(update_fields=['password_reset_code', 'password_reset_expiry'])

        # 3. Gửi email (qua console)
        subject = "Mã Reset Mật khẩu Pet Adoption"
        message = f"""
        Chào {user.username},

        Mã reset mật khẩu của bạn là: {code}

        Mã này sẽ hết hạn trong 10 phút.
        """

        try:
            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER, 
                [user.email],
                fail_silently=False,
            )
            print(f"--- ĐÃ GỬI EMAIL RESET (MÃ: {code}) ĐẾN {user.email} ---")
        except Exception as e:
            print(f"LỖI GỬI EMAIL RESET: {e}")
            return Response(
                {"detail": f"Lỗi khi gửi email: {e}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response(
            {"detail": "Một mã OTP đã được gửi đến email của bạn."},
            status=status.HTTP_200_OK
        )

# 30. API để Xác nhận Mật khẩu Mới
class PasswordResetConfirmView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = PasswordResetConfirmSerializer # Dùng serializer OTP

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        email = data['email']
        code = data['code']

        try:
            user = User.objects.get(email=email, is_active=True)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({"detail": "Email không hợp lệ."}, status=status.HTTP_400_BAD_REQUEST)

        # Kiểm tra mã
        if user.profile.password_reset_code != code:
            return Response({"detail": "Mã reset không đúng."}, status=status.HTTP_400_BAD_REQUEST)

        # Kiểm tra thời gian hết hạn
        if user.profile.is_password_reset_code_expired():
            return Response({"detail": "Mã đã hết hạn. Vui lòng yêu cầu mã mới."}, status=status.HTTP_400_BAD_REQUEST)

        # --- Thành công ---
        user.set_password(data['new_password1']) # Đặt mật khẩu mới
        user.save()

        # Xóa mã sau khi dùng
        user.profile.password_reset_code = None
        user.profile.password_reset_expiry = None
        user.profile.save(update_fields=['password_reset_code', 'password_reset_expiry'])

        return Response(
            {"detail": "Đặt lại mật khẩu thành công!"},
            status=status.HTTP_200_OK
        )
    
# 26. API để upload thêm ảnh vào một bài đăng đã có
class PetImageUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, pet_post_id):
        try:
            pet_post = PetPosting.objects.get(id=pet_post_id)
        except PetPosting.DoesNotExist:
            return Response({"detail": "Bài đăng không tồn tại."}, status=status.HTTP_404_NOT_FOUND)

        # Kiểm tra quyền sở hữu
        if pet_post.user != request.user:
            return Response({"detail": "Bạn không có quyền sửa bài đăng này."}, status=status.HTTP_403_FORBIDDEN)

        images_data = request.data.getlist('images') # Key là 'images'
        if not images_data:
            return Response({"detail": "Không có file ảnh nào được cung cấp."}, status=status.HTTP_400_BAD_REQUEST)

        created_images = []
        for img_file in images_data:
            img_obj = PetImage.objects.create(pet_post=pet_post, image=img_file)
            created_images.append(PetImageSerializer(img_obj).data)

        return Response(created_images, status=status.HTTP_201_CREATED)

# 27. API để xóa một ảnh cụ thể (theo ID của ảnh)
class PetImageDeleteView(generics.DestroyAPIView):
    queryset = PetImage.objects.all()
    serializer_class = PetImageSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Ghi đè để đảm bảo user chỉ xóa được ảnh của bài đăng họ sở hữu
    def get_queryset(self):
        user = self.request.user
        return PetImage.objects.filter(pet_post__user=user)

    # (DestroyAPIView sẽ tự xử lý logic DELETE)


# 28. API ĐỂ BẮT ĐẦU/TÌM MỘT CUỘC HỘI THOẠI
class StartConversationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        recipient_id = request.data.get('recipient_id')
        pet_post_id = request.data.get('pet_post_id') # (Tùy chọn)

        if not recipient_id:
            return Response({"detail": "Thiếu ID người nhận."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            recipient = User.objects.get(id=recipient_id)
        except User.DoesNotExist:
            return Response({"detail": "Người nhận không tồn tại."}, status=status.HTTP_404_NOT_FOUND)

        sender = request.user
        
        # Tìm xem có cuộc hội thoại nào *chỉ* có 2 người này không
        conversation = Conversation.objects.annotate(
            num_participants=Count('participants')
        ).filter(
            participants=sender
        ).filter(
            participants=recipient
        ).filter(
            num_participants=2
        ).first()

        # Nếu chưa có, tạo mới
        if not conversation:
            conversation = Conversation.objects.create()
            conversation.participants.add(sender, recipient)
            
            if pet_post_id:
                try:
                    pet_post = PetPosting.objects.get(id=pet_post_id)
                    conversation.original_pet_post = pet_post
                    conversation.save()
                except PetPosting.DoesNotExist:
                    pass 

        return Response({"conversation_id": conversation.id}, status=status.HTTP_200_OK)

# 29. API ĐỂ LẤY DANH SÁCH CHAT (CHO CHATMENU)
class ConversationListView(generics.ListAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        # Sắp xếp theo 'updated_at' (trường tự động cập nhật khi có tin nhắn mới)
        return user.conversations.all().order_by('-updated_at')
    
    def get_serializer_context(self):
        # Cung cấp 'request' cho serializer
        return {'request': self.request}

# 30. API LẤY LỊCH SỬ TIN NHẮN (CHO CHATMODAL)
class MessageListView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        conversation_id = self.kwargs.get('conversation_id')
        
        if not user.conversations.filter(id=conversation_id).exists():
            return Message.objects.none()
            
        # Sắp xếp MỚI NHẤT TRƯỚC (để phân trang)
        return Message.objects.filter(conversation_id=conversation_id).order_by('-timestamp')

# 31. API ĐÁNH DẤU ĐÃ ĐỌC (CHO CHATMODAL)
class MarkMessagesAsReadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, conversation_id):
        user = request.user
        
        messages_to_mark = Message.objects.filter(
            conversation_id=conversation_id,
            is_read=False
        ).exclude(sender=user) # Chỉ đánh dấu tin nhắn của người khác
        
        updated_count = messages_to_mark.update(is_read=True)
        
        return Response(
            {"detail": f"Đã đánh dấu {updated_count} tin nhắn là đã đọc."},
            status=status.HTTP_200_OK
        )