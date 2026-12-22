from decimal import Decimal
from django.test import SimpleTestCase
from .services import split


class SplitTests(SimpleTestCase):
    def test_equal_split_keeps_every_paisa(self):
        shares = split(Decimal("100"), "equal", {1: 0, 2: 0, 3: 0})
        self.assertEqual(sum(shares.values()), Decimal("100"))
