import unittest
from datetime import date

from returns_policy import Decision, Item, decide_return

DELIVERED = date(2026, 3, 1)


def delivered_item(**fields):
    return Item(**{"price_cents": 11900, "delivered_on": DELIVERED, **fields})


class ReturnDecisionTests(unittest.TestCase):
    def test_types_item_keeps_its_fields_and_defaults(self):
        item = Item(price_cents=11900)
        self.assertEqual(item.price_cents, 11900)
        self.assertEqual(item.shipping_cents, 0)
        self.assertIsNone(item.delivered_on)
        self.assertFalse(item.final_sale)

    def test_R0_unknown_reason_raises(self):
        with self.assertRaises(ValueError):
            decide_return(delivered_item(), date(2026, 3, 5), "too_scratchy")

    def test_R0_negative_price_raises(self):
        with self.assertRaises(ValueError):
            decide_return(delivered_item(price_cents=-1), date(2026, 3, 5), "damaged")

    def test_R0_negative_shipping_share_raises(self):
        with self.assertRaises(ValueError):
            decide_return(delivered_item(shipping_cents=-1), date(2026, 3, 5), "damaged")

    def test_R0_today_before_delivered_date_raises(self):
        with self.assertRaises(ValueError):
            decide_return(delivered_item(), date(2026, 2, 28), "damaged")

    def test_R1_item_without_delivered_date_is_refused_as_not_delivered_yet(self):
        decision = decide_return(Item(price_cents=11900), date(2026, 3, 5), "damaged")
        self.assertFalse(decision.accepted)
        self.assertEqual(decision.message, "not delivered yet")

    def test_R5_final_sale_changed_mind_is_refused_as_final_sale(self):
        decision = decide_return(delivered_item(final_sale=True), date(2026, 3, 5), "changed_mind")
        self.assertFalse(decision.accepted)
        self.assertEqual(decision.message, "final sale")

    def test_R4_past_the_window_is_refused_as_return_window_closed(self):
        decision = decide_return(delivered_item(), date(2026, 6, 1), "changed_mind")
        self.assertFalse(decision.accepted)
        self.assertEqual(decision.message, "return window closed")

    def test_R8_not_delivered_refusal_refunds_nothing(self):
        decision = decide_return(Item(price_cents=11900, shipping_cents=800), date(2026, 3, 5), "damaged")
        self.assertEqual(decision.refund_cents, 0)

    def test_R8_final_sale_refusal_refunds_nothing(self):
        item = delivered_item(shipping_cents=800, final_sale=True)
        decision = decide_return(item, date(2026, 3, 5), "changed_mind")
        self.assertEqual(decision.refund_cents, 0)

    def test_R8_window_closed_refusal_refunds_nothing(self):
        decision = decide_return(delivered_item(shipping_cents=800), date(2026, 6, 1), "damaged")
        self.assertEqual(decision.refund_cents, 0)

    def test_R1_comes_before_R5_when_not_delivered_and_final_sale(self):
        item = Item(price_cents=2400, final_sale=True)
        decision = decide_return(item, date(2026, 3, 5), "changed_mind")
        self.assertEqual(decision.message, "not delivered yet")

    def test_R5_comes_before_R4_when_final_sale_and_past_the_window(self):
        item = delivered_item(final_sale=True)
        decision = decide_return(item, date(2026, 6, 1), "changed_mind")
        self.assertEqual(decision.message, "final sale")

    def test_R2_changed_mind_on_day_30_is_accepted(self):
        decision = decide_return(delivered_item(), date(2026, 3, 31), "changed_mind")
        self.assertTrue(decision.accepted)
        self.assertEqual(decision.message, "accepted")

    def test_R2_changed_mind_on_day_31_is_refused(self):
        decision = decide_return(delivered_item(), date(2026, 4, 1), "changed_mind")
        self.assertFalse(decision.accepted)
        self.assertEqual(decision.message, "return window closed")

    def test_R3_damaged_on_day_60_is_accepted(self):
        decision = decide_return(delivered_item(), date(2026, 4, 30), "damaged")
        self.assertTrue(decision.accepted)
        self.assertEqual(decision.message, "accepted")

    def test_R3_damaged_on_day_61_is_refused(self):
        decision = decide_return(delivered_item(), date(2026, 5, 1), "damaged")
        self.assertFalse(decision.accepted)
        self.assertEqual(decision.message, "return window closed")

    def test_R3_wrong_item_on_day_60_is_accepted(self):
        decision = decide_return(delivered_item(), date(2026, 4, 30), "wrong_item")
        self.assertTrue(decision.accepted)
        self.assertEqual(decision.message, "accepted")

    def test_R3_wrong_item_on_day_61_is_refused(self):
        decision = decide_return(delivered_item(), date(2026, 5, 1), "wrong_item")
        self.assertFalse(decision.accepted)
        self.assertEqual(decision.message, "return window closed")

    def test_R9_final_sale_item_returned_as_damaged_is_accepted(self):
        decision = decide_return(delivered_item(final_sale=True), date(2026, 3, 5), "damaged")
        self.assertTrue(decision.accepted)
        self.assertEqual(decision.message, "accepted")

    def test_R6_fee_on_a_price_that_divides_evenly(self):
        decision = decide_return(delivered_item(price_cents=11900), date(2026, 3, 5), "changed_mind")
        self.assertEqual(decision.refund_cents, 10710)

    def test_R6_fee_on_a_half_cent_rounds_up(self):
        decision = decide_return(delivered_item(price_cents=6455), date(2026, 3, 5), "changed_mind")
        self.assertEqual(decision.refund_cents, 5809)

    def test_R6_changed_mind_does_not_refund_the_shipping_share(self):
        item = delivered_item(price_cents=11900, shipping_cents=800)
        decision = decide_return(item, date(2026, 3, 5), "changed_mind")
        self.assertEqual(decision.refund_cents, 10710)

    def test_R7_damaged_refunds_price_plus_shipping_share_with_no_fee(self):
        item = delivered_item(price_cents=6450, shipping_cents=600)
        decision = decide_return(item, date(2026, 3, 5), "damaged")
        self.assertEqual(decision.refund_cents, 7050)

    def test_R7_wrong_item_refunds_price_plus_shipping_share_with_no_fee(self):
        item = delivered_item(price_cents=6450, shipping_cents=600)
        decision = decide_return(item, date(2026, 3, 5), "wrong_item")
        self.assertEqual(decision.refund_cents, 7050)

    def test_R6_example_linen_throw_changed_mind_on_20_march(self):
        item = Item(price_cents=11900, shipping_cents=800, delivered_on=date(2026, 3, 1))
        decision = decide_return(item, date(2026, 3, 20), "changed_mind")
        self.assertEqual(decision, Decision(True, 10710, "accepted"))

    def test_R7_example_pour_over_set_damaged_on_20_april(self):
        item = Item(price_cents=6450, shipping_cents=600, delivered_on=date(2026, 3, 1))
        decision = decide_return(item, date(2026, 4, 20), "damaged")
        self.assertEqual(decision, Decision(True, 7050, "accepted"))

    def test_R5_example_oak_ladle_final_sale_on_5_march(self):
        item = Item(price_cents=2400, delivered_on=date(2026, 3, 1), final_sale=True)
        decision = decide_return(item, date(2026, 3, 5), "changed_mind")
        self.assertEqual(decision, Decision(False, 0, "final sale"))

    def test_R2_example_linen_throw_changed_mind_on_day_30(self):
        item = Item(price_cents=11900, delivered_on=date(2026, 3, 1))
        decision = decide_return(item, date(2026, 3, 31), "changed_mind")
        self.assertEqual(decision, Decision(True, 10710, "accepted"))

    def test_R4_example_linen_throw_changed_mind_on_day_31(self):
        item = Item(price_cents=11900, delivered_on=date(2026, 3, 1))
        decision = decide_return(item, date(2026, 4, 1), "changed_mind")
        self.assertEqual(decision, Decision(False, 0, "return window closed"))

    def test_R6_example_tea_towel_fee_rounds_half_cent_up(self):
        item = Item(price_cents=6455, delivered_on=date(2026, 3, 1))
        decision = decide_return(item, date(2026, 3, 2), "changed_mind")
        self.assertEqual(decision, Decision(True, 5809, "accepted"))

    def test_R5_example_oak_ladle_final_sale_on_15_april(self):
        item = Item(price_cents=2400, delivered_on=date(2026, 3, 1), final_sale=True)
        decision = decide_return(item, date(2026, 4, 15), "changed_mind")
        self.assertEqual(decision, Decision(False, 0, "final sale"))


if __name__ == "__main__":
    unittest.main()
