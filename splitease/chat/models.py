from django.db import models
from django.contrib.auth.models import User

from expenses.models import Group


class Message(models.Model):
    group = models.ForeignKey(Group, models.CASCADE, related_name="messages")
    sender = models.ForeignKey(User, models.CASCADE, related_name="+")
    text = models.CharField(max_length=500)
    created = models.DateTimeField(auto_now_add=True)
