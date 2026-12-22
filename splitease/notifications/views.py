from django.contrib.auth.decorators import login_required as auth
from django.shortcuts import render


@auth
def notifications(request):
    notes = list(request.user.notes.all()[:50])
    request.user.notes.filter(read=False).update(read=True)
    return render(request, "notifications/list.html", {"notes": notes})
