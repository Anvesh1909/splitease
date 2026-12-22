from django.contrib import messages
from django.contrib.auth.decorators import login_required as auth
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.db import transaction
from django.db.models import Q
from expenses.models import Group
from expenses.services import balances, summary
from expenses.views import my_groups
from .forms import Register, ProfileForm


def register(request):
    account = Register(request.POST or None)
    details = ProfileForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and all([account.is_valid(), details.is_valid()]):
        try:
            with transaction.atomic():
                user = account.save()
                details.save(user)
            login(request, user)
            return redirect("home")
        except (ValueError, OSError) as ex:
            messages.error(request, str(ex))
    return render(
        request,
        "accounts/form.html",
        {"forms": [account, details], "title": "Join the squad"},
    )


@auth
def complete(request):
    old = getattr(request.user, "profile", None)
    initial = {"nickname": old.nickname, "upi": old.upi} if old else {}
    form = ProfileForm(request.POST or None, request.FILES or None, initial=initial)
    if form.is_valid():
        try:
            form.save(request.user)
            return redirect("home")
        except (ValueError, OSError) as ex:
            messages.error(request, str(ex))
    return render(
        request, "accounts/form.html", {"forms": [form], "title": "Your profile"}
    )


@auth
def profile(request, pk):
    person = get_object_or_404(User, pk=pk)
    groups = (
        person.splits.all()
        if request.user.is_superuser
        else Group.objects.filter(members=person).filter(members=request.user)
    )
    return render(
        request,
        "accounts/profile.html",
        {"person": person, "groups": groups, **summary(balances(person))},
    )


@auth
def search(request):
    q = request.GET.get("q", "").strip()
    users = User.objects.select_related("profile").filter(
        Q(username__icontains=q) | Q(profile__nickname__icontains=q)
    )[:50]
    return render(
        request,
        "accounts/search.html",
        {
            "q": q,
            "users": users,
            "groups": my_groups(request.user).filter(name__icontains=q),
        },
    )
