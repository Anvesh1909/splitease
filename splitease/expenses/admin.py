from django.contrib import admin
from .models import Group, Expense, Share

admin.site.register([Group, Expense, Share])
