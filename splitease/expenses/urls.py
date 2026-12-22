from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("groups/<int:pk>/", views.group, name="group"),
    path("groups/<int:pk>/members/", views.add_member, name="add_member"),
    path("groups/<int:pk>/expenses/", views.add_expense, name="add_expense"),
    path("expenses/<int:pk>/delete/", views.delete_expense, name="delete_expense"),
    path("settle/<int:user_id>/", views.settle, name="settle"),
]
