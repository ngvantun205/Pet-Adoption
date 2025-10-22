# pet_adoption_project/asgi.py
import os
import django # <<< THÊM DÒNG NÀY
from django.core.asgi import get_asgi_application

# Cấu hình settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pet_adoption_project.settings')

# <<< THÊM DÒNG NÀY >>>
# Yêu cầu Django tải tất cả ứng dụng (apps) ngay lập tức
django.setup()

# Bây giờ mới import các thành phần phụ thuộc vào Django
from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import AllowedHostsOriginValidator
from .token_auth import TokenAuthMiddleware 
import api.routing

# pet_adoption_project/asgi.py

# ... (các import)

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    
    # <<< XÓA BỎ AllowedHostsOriginValidator ĐI >>>
    "websocket": AuthMiddlewareStack(
        TokenAuthMiddleware( 
            URLRouter(
                api.routing.websocket_urlpatterns
            )
        )
    ),
})