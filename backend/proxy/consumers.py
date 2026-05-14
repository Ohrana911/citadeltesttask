import asyncio
import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth import get_user_model

from .models import VirtualMachine

User = get_user_model()

STATUS_INTERVAL_SEC = 2


class StatusConsumer(AsyncWebsocketConsumer):
    """
    Периодически шлёт JSON: {"status": "connected"|"disconnected"|"no_free_vms"|"error"}.
    user_id в URL — для тестового задания; в проде лучше привязать к JWT при подключении.
    """

    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        await self.accept()
        self._periodic_task = asyncio.create_task(self._send_status_loop())

    async def disconnect(self, close_code):
        if hasattr(self, '_periodic_task'):
            self._periodic_task.cancel()
            try:
                await self._periodic_task
            except asyncio.CancelledError:
                pass

    async def _send_status_loop(self):
        try:
            while True:
                status = await self._compute_status()
                await self.send(text_data=json.dumps({'status': status}))
                await asyncio.sleep(STATUS_INTERVAL_SEC)
        except asyncio.CancelledError:
            raise

    @database_sync_to_async
    def _compute_status(self) -> str:
        if not User.objects.filter(pk=self.user_id).exists():
            return 'error'
        if VirtualMachine.objects.filter(current_user_id=self.user_id, is_active=True).exists():
            return 'connected'
        if not VirtualMachine.objects.filter(is_active=True, current_user__isnull=True).exists():
            return 'no_free_vms'
        return 'disconnected'
