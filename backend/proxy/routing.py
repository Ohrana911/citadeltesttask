from django.urls import path
from . import consumers

websocket_urlpatterns = [
    path('ws/status/<int:user_id>/', consumers.StatusConsumer.as_asgi()),
]
