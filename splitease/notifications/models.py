from django.db import models
from django.contrib.auth.models import User


class Notification(models.Model):
    user = models.ForeignKey(User, models.CASCADE, related_name="notes")
    text = models.CharField(max_length=200)
    link = models.CharField(max_length=100)
    read = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
