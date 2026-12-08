import unittest
from datetime import date

from returns_policy import Decision, Item, decide_return

MARCH_1 = date(2027, 3, 1)


def item(price, shipping=0, delivered=MARCH_1, final_sale=False):
    return Item(price_cents=price, shipping_cents=shipping, delivered_on=delivered, final_sale=final_sale)


class Acceptance(unittest.TestCase):
    def check(self, decision, accepted, refund, message):
        self.assertIsInstance(decision, Decision)
        self.assertEqual((decision.accepted, decision.refund_cents, decision.message), (accepted, refund, message))

    def test_R0_unknown_reason(self):
        for reason in ("too_small", "Damaged", "", "changed mind"):
            with self.assertRaises(ValueError):
                decide_return(item(1000), date(2027, 3, 2), reason)

    def test_R0_negative_price(self):
        with self.assertRaises(ValueError):
            decide_return(item(-1), date(2027, 3, 2), "damaged")

    def test_R0_negative_shipping(self):
        with self.assertRaises(ValueError):
            decide_return(item(1000, shipping=-1), date(2027, 3, 2), "damaged")

    def test_R0_today_before_delivery(self):
        with self.assertRaises(ValueError):
            decide_return(item(1000, delivered=date(2027, 3, 10)), date(2027, 3, 5), "changed_mind")

    def test_R0_bad_reason_wins_over_not_delivered(self):
        with self.assertRaises(ValueError):
            decide_return(item(1000, delivered=None), date(2027, 3, 5), "too_small")

    def test_R1_not_delivered(self):
        for reason in ("changed_mind", "damaged", "wrong_item"):
            self.check(decide_return(item(1000, 500, delivered=None), date(2027, 3, 5), reason), False, 0, "not delivered yet")

    def test_R1_beats_R5(self):
        self.check(decide_return(item(2400, delivered=None, final_sale=True), date(2027, 3, 5), "changed_mind"),
                   False, 0, "not delivered yet")

    def test_R5_final_sale(self):
        self.check(decide_return(item(2400, final_sale=True), date(2027, 3, 5), "changed_mind"), False, 0, "final sale")

    def test_R5_beats_R4(self):
        self.check(decide_return(item(2400, final_sale=True), date(2027, 4, 15), "changed_mind"), False, 0, "final sale")

    def test_R2_day_0_and_day_30_accepted(self):
        self.check(decide_return(item(11900), MARCH_1, "changed_mind"), True, 10710, "accepted")
        self.check(decide_return(item(11900), date(2027, 3, 31), "changed_mind"), True, 10710, "accepted")

    def test_R4_day_31_refused(self):
        self.check(decide_return(item(11900), date(2027, 4, 1), "changed_mind"), False, 0, "return window closed")

    def test_R3_day_60_accepted_day_61_refused(self):
        for reason in ("damaged", "wrong_item"):
            self.check(decide_return(item(6450, 600), date(2027, 4, 30), reason), True, 7050, "accepted")
            self.check(decide_return(item(6450, 600), date(2027, 5, 1), reason), False, 0, "return window closed")

    def test_R3_day_31_still_open_for_damaged(self):
        self.check(decide_return(item(6450, 600), date(2027, 4, 1), "damaged"), True, 7050, "accepted")

    def test_R9_final_sale_damaged_is_accepted(self):
        self.check(decide_return(item(2400, 500, final_sale=True), date(2027, 3, 5), "damaged"), True, 2900, "accepted")
        self.check(decide_return(item(2400, 500, final_sale=True), date(2027, 3, 5), "wrong_item"), True, 2900, "accepted")

    def test_R6_fee_rounds_half_up(self):
        self.check(decide_return(item(6455), date(2027, 3, 2), "changed_mind"), True, 5809, "accepted")
        self.check(decide_return(item(6454), date(2027, 3, 2), "changed_mind"), True, 5809, "accepted")
        self.check(decide_return(item(6445), date(2027, 3, 2), "changed_mind"), True, 5800, "accepted")
        self.check(decide_return(item(5), date(2027, 3, 2), "changed_mind"), True, 4, "accepted")
        self.check(decide_return(item(4), date(2027, 3, 2), "changed_mind"), True, 4, "accepted")

    def test_R6_shipping_not_refunded_for_changed_mind(self):
        self.check(decide_return(item(11900, 800), date(2027, 3, 20), "changed_mind"), True, 10710, "accepted")

    def test_R6_zero_price(self):
        self.check(decide_return(item(0), date(2027, 3, 2), "changed_mind"), True, 0, "accepted")

    def test_R7_price_plus_shipping_no_fee(self):
        self.check(decide_return(item(6450, 600), date(2027, 4, 20), "damaged"), True, 7050, "accepted")
        self.check(decide_return(item(6450), date(2027, 4, 20), "wrong_item"), True, 6450, "accepted")

    def test_R8_refused_refunds_nothing(self):
        self.assertEqual(decide_return(item(11900, 800), date(2027, 6, 1), "damaged").refund_cents, 0)

    def test_refund_is_an_int(self):
        self.assertIs(type(decide_return(item(6455), date(2027, 3, 2), "changed_mind").refund_cents), int)

    def test_decision_does_not_depend_on_the_clock(self):
        long_ago = Item(price_cents=11900, delivered_on=date(1999, 1, 1))
        self.check(decide_return(long_ago, date(1999, 1, 20), "changed_mind"), True, 10710, "accepted")


if __name__ == "__main__":
    unittest.main()
