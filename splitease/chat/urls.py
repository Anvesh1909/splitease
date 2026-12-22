from django.urls import path
from . import views

urlpatterns = [
    path("groups/<int:pk>/chat/", views.send, name="chat"),
]
