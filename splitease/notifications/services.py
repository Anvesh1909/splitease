from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from .models import Notification


def push(user_ids, data):
    layer = get_channel_layer()
    for user_id in user_ids:
        async_to_sync(layer.group_send)(
            f"user_{user_id}", {"type": "push", "data": data}
        )


def notify(group, actor, text):
    ids = list(group.members.exclude(id=actor.id).values_list("id", flat=True))
    link = f"/groups/{group.id}/"
    Notification.objects.bulk_create(
        [Notification(user_id=i, text=text[:200], link=link) for i in ids]
    )
    transaction.on_commit(
        lambda: push(ids, {"kind": "note", "text": text, "link": link})
    )
