# api/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import Message, PetPosting
from .serializers import NotificationSerializer # Cần import serializer để dùng trong hàm helper (nếu cần)

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        """
        Được gọi khi WebSocket được kết nối.
        Tham gia vào cả room chat chung của bài đăng và room notification riêng của user.
        """
        self.user = self.scope['user'] # Lấy user đang kết nối (từ TokenAuthMiddleware)

        # --- Logic cho chat room của bài đăng ---
        try:
            # Lấy post_id từ URL (ví dụ: /ws/chat/1/)
            self.post_id = self.scope['url_route']['kwargs']['post_id']
            self.room_group_name = f'chat_{self.post_id}'

            # Tham gia vào "room" (nhóm) chat của bài đăng
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
        except KeyError:
            # Xử lý trường hợp URL không đúng định dạng hoặc thiếu post_id
            await self.close(code=4004) # Mã lỗi tùy chỉnh
            return
        except Exception as e:
            # Xử lý lỗi chung khác nếu có
            print(f"Error joining chat room: {e}")
            await self.close(code=4005)
            return

        # --- Logic cho room notification riêng của user ---
        if self.user.is_authenticated:
            # Tham gia vào group notification riêng của user
            self.notification_group_name = f'notifications_{self.user.id}'
            await self.channel_layer.group_add(
                self.notification_group_name,
                self.channel_name
            )

        # Chấp nhận kết nối WebSocket
        await self.accept()

    async def disconnect(self, close_code):
        """
        Được gọi khi WebSocket ngắt kết nối.
        Rời khỏi các group đã tham gia.
        """
        # --- Rời khỏi room chat ---
        if hasattr(self, 'room_group_name'):
             await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

        # --- Rời khỏi room notification ---
        if hasattr(self, 'notification_group_name'):
             await self.channel_layer.group_discard(
                self.notification_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        """
        Nhận tin nhắn từ WebSocket (chỉ xử lý tin nhắn CHAT).
        Lưu tin nhắn vào DB và gửi lại cho mọi người trong chat room.
        """
        sender = self.scope['user']

        # 1. Kiểm tra xác thực
        if not sender.is_authenticated:
            await self.send_error("Authentication required.")
            return

        # 2. Parse JSON và kiểm tra định dạng
        try:
            data = json.loads(text_data)
            message_content = data['message']
            receiver_id = data['receiver_id']
            # Đảm bảo message và receiver_id không rỗng (có thể thêm kiểm tra khác)
            if not message_content or not receiver_id:
                 raise ValueError("Message or receiver_id cannot be empty.")
        except json.JSONDecodeError:
            await self.send_error("Invalid JSON format.")
            return
        except (KeyError, ValueError) as e:
            await self.send_error(f"Missing or invalid key in JSON: {e}")
            return

        # 3. Lưu tin nhắn vào database (dùng hàm async helper)
        try:
            message_obj = await self.save_message(sender, receiver_id, self.post_id, message_content)
        except User.DoesNotExist:
             await self.send_error("Receiver user does not exist.")
             return
        except PetPosting.DoesNotExist:
             await self.send_error("Pet posting does not exist.")
             return
        except Exception as e: # Bắt các lỗi khác khi lưu DB
            await self.send_error(f"Could not save message: {e}")
            return

        # 4. Gửi tin nhắn đến group chat
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message', # Tên hàm xử lý sự kiện này
                'message': message_obj.content, # Gửi nội dung đã lưu
                'sender_id': sender.id,
                'sender_username': sender.username,
                'timestamp': message_obj.timestamp.isoformat() # Định dạng ISO 8601
            }
        )

    # --- Các hàm xử lý sự kiện từ group_send ---

    async def chat_message(self, event):
        """
        Gửi tin nhắn CHAT từ group xuống client WebSocket.
        """
        await self.send(text_data=json.dumps({
            'type': 'chat', # Thêm 'type' để client phân biệt
            'payload': {
                'message': event['message'],
                'sender_id': event['sender_id'],
                'sender_username': event['sender_username'],
                'timestamp': event['timestamp']
            }
        }))

    async def send_notification(self, event):
        """
        Gửi THÔNG BÁO từ group xuống client WebSocket.
        Hàm này được gọi bởi async_to_sync trong view khi có thông báo mới.
        """
        notification_data = event['notification']
        await self.send(text_data=json.dumps({
            'type': 'notification', # Thêm 'type' để client phân biệt
            'payload': notification_data
        }))

    # --- Các hàm Helper ---

    @database_sync_to_async
    def save_message(self, sender, receiver_id, post_id, content):
        """
        Hàm đồng bộ để tương tác với Django ORM (database).
        """
        # Truy vấn các đối tượng liên quan
        receiver = User.objects.get(id=receiver_id)
        post = PetPosting.objects.get(id=post_id)

        # (Tùy chọn) Thêm logic kiểm tra quyền chat ở đây:
        # Ví dụ: chỉ cho phép Giver và Adopter liên quan đến post đó mới được chat
        # if sender != post.user and sender != người_gửi_request_được_chấp_nhận:
        #     raise PermissionError("You do not have permission to chat here.")

        # Tạo và trả về đối tượng Message đã lưu
        return Message.objects.create(
            sender=sender,
            receiver=receiver,
            pet_post=post,
            content=content
        )

    async def send_error(self, message):
        """
        Gửi thông báo lỗi về cho client WebSocket đã gửi tin nhắn lỗi.
        """
        await self.send(text_data=json.dumps({
            'type': 'error',
            'message': message
        }))
    async def send_notification(self, event):
        """
        Gửi THÔNG BÁO từ group xuống client WebSocket.
        """
        print(f">>> Consumer nhận được sự kiện send_notification: {event}") # <<< THÊM PRINT NÀY
        notification_data = event['notification']
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'payload': notification_data
        }))