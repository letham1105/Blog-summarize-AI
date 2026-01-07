from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.utils import timezone
from .models import Post, Notification
from .summarizer import generate_summaries


@receiver(pre_save, sender=Post)
def auto_generate_summary(sender, instance, **kwargs):
    """Tự động tạo tóm tắt AI chỉ khi cần"""
    if instance.body and len(instance.body.split()) > 50:
        # Chỉ generate khi chưa có summary hoặc là bài mới (chưa có pk)
        if not instance.summary_medium or instance.pk is None:
            try:
                short, medium, detailed = generate_summaries(instance.body)
                instance.summary_short = short
                instance.summary_medium = medium
                instance.summary_detailed = detailed
                instance.summary_generated_at = timezone.now()
            except Exception as e:
                print("Lỗi tạo summary:", e)


def create_notification(user, event, text, broadcast_to_admin=False):
    """Tạo notification và gửi realtime"""
    Notification.objects.create(user=user, event=event, message=text)

    channel_layer = get_channel_layer()
    if channel_layer:
        # gửi tới user
        async_to_sync(channel_layer.group_send)(
            f"user_{user.id}",
            {
                "type": "send_notification",
                "message": {
                    "event": event,
                    "text": text,
                    "userId": user.id
                }
            }
        )
        if broadcast_to_admin:
            async_to_sync(channel_layer.group_send)(
                "admins",
                {
                    "type": "send_notification",
                    "message": {
                        "event": event,
                        "text": text,
                        "userId": None
                    }
                }
            )


@receiver(post_save, sender=Post)
def post_notification_handler(sender, instance, created, **kwargs):
    """
    - Khi user tạo bài mới → thông báo admin "có bài chờ duyệt"
    - Khi admin approve/reject → thông báo tác giả
    """
    # Lấy status cũ nếu có
    old_status = getattr(instance, "_old_status", None)

    # Bài mới do user tạo → pending
    if created and instance.status == "pending":
        # gửi tới admin
        create_notification(
            user=instance.author,
            event="post_pending",
            text=f"Bài '{instance.title}' đang chờ duyệt",
            broadcast_to_admin=True
        )

    # Admin approve bài
    if old_status != "published" and instance.status == "published":
        create_notification(
            user=instance.author,
            event="post_approved",
            text=f"Bài '{instance.title}' đã được duyệt"
        )

    # Admin reject bài
    if old_status != "rejected" and instance.status == "rejected":
        create_notification(
            user=instance.author,
            event="post_rejected",
            text=f"Bài '{instance.title}' đã bị từ chối"
        )

# Lưu status cũ trước khi save
@receiver(pre_save, sender=Post)
def save_old_status(sender, instance, **kwargs):
    if instance.pk:
        old = Post.objects.filter(pk=instance.pk).first()
        if old:
            instance._old_status = old.status
    else:
        instance._old_status = None  # bài mới → old_status = None