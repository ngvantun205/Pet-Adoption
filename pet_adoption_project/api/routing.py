# api/routing.py
from django.urls import re_path
from . import consumers
import api.routing

websocket_urlpatterns = [
    re_path(r'ws/chat/room/(?P<conversation_id>\d+)/$', consumers.ChatConsumer.as_asgi()),
]