from django.contrib.auth.decorators import login_required as auth
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from expenses.views import my_groups
from notifications.services import notify, push
from .models import Message


@auth
@require_POST
def send(request, pk):
    group = get_object_or_404(my_groups(request.user), pk=pk)
    text = request.POST.get("text", "").strip()[:500]
    if text:
        Message.objects.create(group=group, sender=request.user, text=text)
        ids = set(group.members.values_list("id", flat=True)) | {request.user.id}
        push(
            ids,
            {
                "kind": "chat",
                "group": group.id,
                "sender": request.user.username,
                "text": text,
            },
        )
        notify(group, request.user, f"💬 {request.user.username} in {group.name}")
    return HttpResponse(status=204)
