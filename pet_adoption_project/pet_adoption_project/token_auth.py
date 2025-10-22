# pet_adoption_project/token_auth.py
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from rest_framework.authtoken.models import Token
from urllib.parse import parse_qs

@database_sync_to_async
def get_user(scope):
    """
    Hàm lấy user từ token trong query string của WebSocket.
    """
    # Lấy query string từ scope
    query_string = scope.get('query_string', b'').decode('utf-8')
    # Parse query string
    params = parse_qs(query_string)
    
    token_key = params.get('token', [None])[0]
    if token_key:
        try:
            token = Token.objects.get(key=token_key)
            return token.user
        except Token.DoesNotExist:
            return AnonymousUser()
    return AnonymousUser()

class TokenAuthMiddleware:
    """
    Middleware xác thực token tùy chỉnh cho WebSocket.
    """
    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        # Lấy user từ token
        scope['user'] = await get_user(scope)
        return await self.inner(scope, receive, send)