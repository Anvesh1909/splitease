from collections import defaultdict
from decimal import Decimal, ROUND_DOWN
from .models import Expense

CENT = Decimal("0.01")


def split(total, mode, values):
    """values: {user_id: Decimal} for the people included. Returns {user_id: amount}."""
    ids = list(values)
    if not ids:
        raise ValueError("Pick at least one person.")
    if mode != "adjust" and any(v < 0 for v in values.values()):
        raise ValueError("Values cannot be negative.")
    if mode == "exact":
        if sum(values.values()) != total:
            raise ValueError(f"Exact amounts must add up to {total}.")
        return values
    if mode == "percent" and sum(values.values()) != 100:
        raise ValueError("Percentages must add up to 100.")
    extra = values if mode == "adjust" else {i: Decimal(0) for i in ids}
    base = total - sum(extra.values())
    weight = values if mode in ("percent", "shares") else {i: Decimal(1) for i in ids}
    tw = sum(weight.values())
    if tw <= 0 or base < 0:
        raise ValueError("Check the split values.")
    out = {i: (base * weight[i] / tw).quantize(CENT, ROUND_DOWN) for i in ids}
    left = int((base - sum(out.values())) / CENT)
    for i in [i for i in ids if weight[i] > 0][:left]:
        out[i] += CENT
    result = {i: out[i] + extra[i] for i in ids}
    if any(v < 0 for v in result.values()):
        raise ValueError("An adjustment makes a share negative.")
    return result


def balances(user, group=None):
    """{other_user: amount}. Positive: they owe user. Negative: user owes them."""
    qs = Expense.objects.filter(group=group) if group else Expense.objects.all()
    net = defaultdict(Decimal)
    for e in qs.select_related("paid_by").prefetch_related("shares__user"):
        for s in e.shares.all():
            if s.user_id == e.paid_by_id:
                continue
            if e.paid_by_id == user.id:
                net[s.user] += s.amount
            elif s.user_id == user.id:
                net[e.paid_by] -= s.amount
    return {u: a for u, a in net.items() if a}


def summary(bal):
    get = sum((a for a in bal.values() if a > 0), Decimal(0))
    give = -sum((a for a in bal.values() if a < 0), Decimal(0))
    return {"get": get, "give": give, "rows": [(u, a, abs(a)) for u, a in bal.items()]}
