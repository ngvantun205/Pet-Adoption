# api/routing.py
from django.urls import re_path
from . import consumers
import api.routing

websocket_urlpatterns = [
    # Định nghĩa URL cho WebSocket
    # ws://<domain>/ws/chat/<post_id>/


    re_path(r'ws/chat/(?P<post_id>\d+)/$', consumers.ChatConsumer.as_asgi()),
]