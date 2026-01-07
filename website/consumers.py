from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

import jwt, json
from django.conf import settings

class PostConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        from django.contrib.auth.models import AnonymousUser
        from django.contrib.auth import get_user_model
        User = get_user_model()

        # Lấy token từ query string
        query_string = self.scope.get("query_string", b"").decode()
        params = dict(param.split("=") for param in query_string.split("&") if "=" in param)
        token = params.get("token")

        if not token:
            await self.close()
            return

        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user = await database_sync_to_async(User.objects.get)(id=payload["user_id"])
        except Exception:
            user = AnonymousUser()

        # Gán user vào scope
        self.scope["user"] = user

        if user.is_anonymous:
            await self.close()
            return

        # Thêm vào group user
        await self.channel_layer.group_add(f"user_{user.id}", self.channel_name)
        # Nếu admin, thêm vào group admins
        if user.is_staff or user.is_superuser:
            await self.channel_layer.group_add("admins", self.channel_name)

        await self.accept()
        print(f"WS connected: {user.username}")

    async def disconnect(self, close_code):
        user = self.scope.get("user")
        if user and not user.is_anonymous:
            await self.channel_layer.group_discard(f"user_{user.id}", self.channel_name)
            if user.is_staff or user.is_superuser:
                await self.channel_layer.group_discard("admins", self.channel_name)
        print(f"WS disconnected: {getattr(user, 'username', 'Anonymous')}")

    async def send_notification(self, event):
        # event["message"] = {"event": ..., "text": ...}
        await self.send(text_data=json.dumps(event["message"]))
