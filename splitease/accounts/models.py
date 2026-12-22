from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(User, models.CASCADE, related_name="profile")
    nickname = models.CharField(max_length=30)
    upi = models.CharField(max_length=60, blank=True)
    photo = models.ImageField(upload_to="avatars")
