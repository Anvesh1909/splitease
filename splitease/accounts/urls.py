from django.urls import path
from . import views

urlpatterns = [
    path("register/", views.register, name="register"),
    path("complete/", views.complete, name="complete"),
    path("users/<int:pk>/", views.profile, name="profile"),
    path("search/", views.search, name="search"),
]
