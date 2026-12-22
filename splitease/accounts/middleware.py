from django.shortcuts import redirect
from .models import Profile


class RequireProfile:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        free = ("/complete/", "/logout/", "/media/", "/static/", "/healthz/")
        if request.user.is_authenticated and not request.path.startswith(free):
            if not Profile.objects.filter(user=request.user).exclude(photo="").exists():
                return redirect("complete")
        return self.get_response(request)
