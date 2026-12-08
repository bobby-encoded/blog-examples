# Spec 001: Can this item be returned?

## Why

Ladle & Loom's support desk answers "can I return this?" by reading the policy page and counting days on a calendar.
Two agents can give two answers for the same order. We want one function that gives the answer and the refund
amount, so the website, the support tool and the emails all say the same thing.

## What

Given one unit of one item from an order, the date the customer asks, and the customer's reason, decide whether the
item can be returned and how much is refunded.

## Words

- **Item:** one unit of one product on an order. It has a price paid, a shipping share, a delivered date (or none)
  and a final-sale flag.
- **Price paid:** what the customer paid for this unit, after any discount and before tax, in cents.
- **Shipping share:** the part of the order's shipping that the caller attributes to this unit, in cents. This
  function does not split an order's shipping. It refunds the share it is given.
- **Delivered date:** the calendar day the carrier marked the parcel delivered, in the shop's time zone. An item that
  has not been delivered has none.
- **Today:** the calendar day the customer asks for the return, in the shop's time zone.
- **Day count:** today minus the delivered date, in whole days. The delivered date itself is day 0.
- **Final sale:** an item sold at clearance that cannot be returned for a change of mind.
- **Reason:** exactly one of `changed_mind`, `damaged`, `wrong_item`.

## Inputs and outputs

- Input: an item, today (a date) and a reason (text).
- Output: a decision with three parts.
  - `accepted`: true or false.
  - `refund_cents`: a whole number of cents. Zero when the return is refused.
  - `message`: `"accepted"` when the return is accepted. Otherwise the one refusal message from the rules below.

## Rules

Written in EARS form: WHEN something is true, THE SYSTEM SHALL do something.

Bad input is checked first, then the refusals in the order R1, R5, R4. The first one that applies is the answer.

- **R0.** WHEN the reason is not one of the three listed, or the price paid or shipping share is negative, or today
  is before the delivered date, THE SYSTEM SHALL raise an error and decide nothing.
- **R1.** WHEN the item has no delivered date THE SYSTEM SHALL refuse the return with the message "not delivered yet".
- **R5.** WHEN the item is final sale and the reason is `changed_mind` THE SYSTEM SHALL refuse the return with the
  message "final sale".
- **R4.** WHEN the day count is greater than the return window for the reason THE SYSTEM SHALL refuse the return with
  the message "return window closed".
- **R2.** WHEN the reason is `changed_mind` THE SYSTEM SHALL use a return window of 30 days. Day 30 is still accepted.
- **R3.** WHEN the reason is `damaged` or `wrong_item` THE SYSTEM SHALL use a return window of 60 days. Day 60 is
  still accepted.
- **R9.** WHEN the item is final sale and the reason is `damaged` or `wrong_item` THE SYSTEM SHALL treat it like any
  other item.
- **R6.** WHEN a return is accepted for `changed_mind` THE SYSTEM SHALL refund the price paid less a restocking fee.
  The fee is 10% of the price paid, rounded to a whole cent with halves rounded up. The shipping share is not
  refunded.
- **R7.** WHEN a return is accepted for `damaged` or `wrong_item` THE SYSTEM SHALL refund the price paid plus the
  shipping share, with no fee.
- **R8.** WHEN a return is refused THE SYSTEM SHALL refund nothing.

## Out of scope

Exchanges and store credit. Tax. Quantities above one and multi-packs. Splitting an order's shipping between items.
Whether the item was already returned: the caller keeps that record. How the refund is paid.

## Done when

Every rule above has a passing test that names it, and the examples below give these answers.

| Item | Delivered | Today | Reason | Answer |
|---|---|---|---|---|
| Linen throw, $119.00, shipping share $8.00 | 1 March | 20 March | changed_mind | accepted, refund $107.10 |
| Pour-over set, $64.50, shipping share $6.00 | 1 March | 20 April | damaged | accepted, refund $70.50 |
| Oak ladle, $24.00, final sale | 1 March | 5 March | changed_mind | refused, "final sale" |
| Linen throw, $119.00 | 1 March | 31 March (day 30) | changed_mind | accepted, refund $107.10 |
| Linen throw, $119.00 | 1 March | 1 April (day 31) | changed_mind | refused, "return window closed" |
| Tea towel, $64.55 | 1 March | 2 March | changed_mind | accepted, refund $58.09 (fee $6.46) |
| Oak ladle, $24.00, final sale | 1 March | 15 April | changed_mind | refused, "final sale" |
