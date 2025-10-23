# api/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import Message, Conversation, Notification
from .serializers import NotificationSerializer, MessageSerializer # <<< IMPORT MessageSerializer

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        """
        Kết nối dựa trên conversation_id.
        """
        self.user = self.scope['user']
        if not self.user.is_authenticated:
            await self.close(code=4001)
            return

        try:
            self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
            
            if not await self.is_user_in_conversation(self.user, self.conversation_id):
                 await self.close(code=4003) # Không có quyền
                 return

            self.room_group_name = f'chat_{self.conversation_id}'
            
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            
            self.notification_group_name = f'notifications_{self.user.id}'
            await self.channel_layer.group_add(
                self.notification_group_name,
                self.channel_name
            )
            
            await self.accept()

        except (KeyError, ValueError, Conversation.DoesNotExist):
            await self.close(code=4004)
            
    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
             await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
        if hasattr(self, 'notification_group_name'):
             await self.channel_layer.group_discard(
                self.notification_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        """
        Nhận tin nhắn.
        """
        sender = self.scope['user']
        try:
            data = json.loads(text_data)
            message_content = data['message']
            if not message_content:
                 raise ValueError("Message cannot be empty.")
        except Exception as e:
            await self.send_error(f"Invalid JSON format or missing 'message': {e}")
            return

        try:
            conversation, receiver = await self.get_convo_and_receiver(self.conversation_id, sender)
        except Conversation.DoesNotExist:
            await self.send_error("Conversation does not exist.")
            return
        except Exception as e:
            await self.send_error(f"Error finding conversation: {e}")
            return

        # Lưu tin nhắn vào DB
        try:
            message_obj = await self.save_message(sender, conversation, message_content)
            serialized_message = await self.serialize_message(message_obj)
        except Exception as e:
             await self.send_error(f"Could not save message: {e}")
             return

        # Gửi tin nhắn đến group chat (phòng chung)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message', 
                'message_data': serialized_message 
            }
        )
        
        # Gửi thông báo "tin nhắn mới" (chấm đỏ) đến kênh riêng của người nhận
        if receiver:
            notification_text = f"Bạn có tin nhắn mới từ {sender.username}."
            await self.channel_layer.group_send(
                f'notifications_{receiver.id}', # Group cá nhân của người nhận
                {
                    'type': 'new_message_notification', 
                    'message': notification_text,
                    'conversation_id': self.conversation_id
                }
            )

    # --- Group Send Handlers ---

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'chat', 
            'payload': event['message_data'] 
        }))

    async def send_notification(self, event):
        await self.send(text_data=json.dumps({ 'type': 'notification', 'payload': event['notification'] }))
        
    async def new_message_notification(self, event):
        await self.send(text_data=json.dumps({ 'type': 'new_message', 'payload': event['payload'] }))

    async def send_error(self, message):
        await self.send(text_data=json.dumps({ 'type': 'error', 'message': message }))

    # --- Các hàm DB (Sửa lại) ---

    @database_sync_to_async
    def is_user_in_conversation(self, user, conversation_id):
        # Kiểm tra xem user có trong phòng chat này không
        return Conversation.objects.filter(id=conversation_id, participants=user).exists()

    @database_sync_to_async
    def get_convo_and_receiver(self, conversation_id, sender):
        convo = Conversation.objects.prefetch_related('participants').get(id=conversation_id)
        receiver = convo.participants.exclude(id=sender.id).first()
        return convo, receiver

    @database_sync_to_async
    def save_message(self, sender, conversation, content):
        # Cập nhật trường 'updated_at' của Conversation
        conversation.save() # (Chạm vào updated_at)
        
        return Message.objects.create(
            sender=sender, 
            conversation=conversation,
            content=content
            # is_read=False (Mặc định)
        )
        
    @database_sync_to_async
    def serialize_message(self, message_obj):
        # Dùng MessageSerializer để đảm bảo 100% khớp với API
        return MessageSerializer(message_obj).data