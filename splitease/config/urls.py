from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.urls import include, path
from django.views.static import serve

login_view = auth_views.LoginView.as_view(
    template_name="accounts/form.html", extra_context={"title": "Log in"}
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", login_view, name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path(
        "media/<path:path>",
        login_required(serve),
        {"document_root": settings.MEDIA_ROOT},
    ),
    path("healthz/", lambda request: HttpResponse("ok")),
    path("", include("accounts.urls")),
    path("", include("expenses.urls")),
    path("", include("chat.urls")),
    path("", include("notifications.urls")),
]
