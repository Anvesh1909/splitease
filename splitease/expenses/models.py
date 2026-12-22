from django.db import models
from django.contrib.auth.models import User


class Group(models.Model):
    name = models.CharField(max_length=60)
    emoji = models.CharField(max_length=8, default="🎉")
    members = models.ManyToManyField(User, related_name="splits")

    def __str__(self):
        return self.name


class Expense(models.Model):
    group = models.ForeignKey(Group, models.CASCADE, related_name="expenses")
    title = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_by = models.ForeignKey(User, models.PROTECT, related_name="+")
    created_by = models.ForeignKey(User, models.PROTECT, related_name="+")
    is_settlement = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]


class Share(models.Model):
    expense = models.ForeignKey(Expense, models.CASCADE, related_name="shares")
    user = models.ForeignKey(User, models.PROTECT, related_name="+")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
