from django.contrib import messages
from django.contrib.auth.decorators import login_required as auth
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from decimal import Decimal, InvalidOperation
from django.db import transaction
from django.views.decorators.http import require_POST
from notifications.services import notify
from .models import Group, Expense, Share
from .services import split, balances, summary


def my_groups(u):
    return Group.objects.all() if u.is_superuser else u.splits.all()


@auth
def home(request):
    if request.method == "POST" and request.POST.get("name", "").strip():
        g = Group.objects.create(
            name=request.POST["name"].strip()[:60],
            emoji=request.POST.get("emoji", "🎉")[:8],
        )
        g.members.add(request.user)
        return redirect("group", g.id)
    return render(
        request,
        "expenses/home.html",
        {"groups": my_groups(request.user), **summary(balances(request.user))},
    )


@auth
def group(request, pk):
    g = get_object_or_404(my_groups(request.user), pk=pk)
    members = list(g.members.select_related("profile"))
    return render(
        request,
        "expenses/group.html",
        {
            "g": g,
            "members": members,
            "expenses": g.expenses.select_related("paid_by")[:50],
            "chat": reversed(
                g.messages.select_related("sender__profile").order_by("-created")[:50]
            ),
            "others": User.objects.exclude(splits=g),
            **summary(balances(request.user, g)),
        },
    )


@auth
@require_POST
def add_member(request, pk):
    g = get_object_or_404(my_groups(request.user), pk=pk)
    u = User.objects.filter(username=request.POST.get("username", "").strip()).first()
    if u and not g.members.filter(id=u.id).exists():
        g.members.add(u)
        notify(g, request.user, f"{u.username} joined {g.name}")
    else:
        messages.error(request, "No such user, or already in the group.")
    return redirect("group", pk)


@auth
@require_POST
def add_expense(request, pk):
    g = get_object_or_404(my_groups(request.user), pk=pk)
    p, members = request.POST, {str(m.id): m for m in g.members.all()}
    try:
        total = Decimal(p["amount"]).quantize(Decimal("0.01"))
        if not 0 < total < 10**8:
            raise ValueError("Enter a valid amount.")
        values = {
            i: Decimal(p.get(f"v{i}") or 0) for i in p.getlist("who") if i in members
        }
        if not all(v.is_finite() for v in values.values()):
            raise ValueError("Enter valid numbers.")
        shares = split(total, p.get("mode"), values)
        payer, title = members[p["paid_by"]], p["title"].strip()[:100]
        if not title:
            raise ValueError("Add a description.")
        with transaction.atomic():
            e = Expense.objects.create(
                group=g,
                title=title,
                amount=total,
                paid_by=payer,
                created_by=request.user,
            )
            Share.objects.bulk_create(
                [Share(expense=e, user=members[i], amount=a) for i, a in shares.items()]
            )
            notify(
                g,
                request.user,
                f"{request.user.username} added {title} ({total}) in {g.name}",
            )
    except (ValueError, KeyError, InvalidOperation) as ex:
        messages.error(
            request,
            str(ex) if type(ex) is ValueError else "Check the amount and split values.",
        )
    return redirect("group", pk)


@auth
@require_POST
def delete_expense(request, pk):
    e = get_object_or_404(Expense, pk=pk, group__in=my_groups(request.user))
    if request.user.is_superuser or request.user.id in (e.created_by_id, e.paid_by_id):
        notify(e.group, request.user, f"{request.user.username} deleted {e.title}")
        e.delete()
    else:
        messages.error(request, "Only the creator or payer can delete this.")
    return redirect("group", e.group_id)


@auth
@require_POST
def settle(request, user_id):
    other, me = get_object_or_404(User, pk=user_id), request.user
    groups = Group.objects.filter(members=me).filter(members=other)
    if request.POST.get("group"):
        groups = groups.filter(pk=request.POST["group"])
    with transaction.atomic():
        for g in groups.select_for_update():
            amt = balances(me, g).get(other)
            if not amt:
                continue
            payer, payee = (other, me) if amt > 0 else (me, other)
            e = Expense.objects.create(
                group=g,
                title=f"{payer.username} paid {payee.username}",
                amount=abs(amt),
                paid_by=payer,
                created_by=me,
                is_settlement=True,
            )
            Share.objects.create(expense=e, user=payee, amount=abs(amt))
            notify(g, me, f"Settled: {e.title} ({e.amount}) in {g.name}")
    return redirect(
        request.POST.get("group")
        and f"/groups/{int(request.POST['group'])}/"
        or f"/users/{user_id}/"
    )
