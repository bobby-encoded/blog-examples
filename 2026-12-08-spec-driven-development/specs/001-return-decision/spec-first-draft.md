# Spec 001: Can this item be returned?

## Why

Ladle & Loom's support desk answers "can I return this?" by reading the policy page and counting days on a calendar.
Two agents can give two answers for the same order. We want one function that gives the answer and the refund
amount, so the website, the support tool and the emails all say the same thing.

## What

Given one item from an order, today's date and the customer's reason, decide whether the item can be returned and
how much is refunded.

## Words

- **Delivered date:** the day the carrier marked the parcel delivered. An item that has not been delivered has none.
- **Return window:** the number of days after the delivered date during which a return is accepted.
- **Final sale:** an item sold at clearance that cannot be returned for a change of mind.
- **Reason:** one of `changed_mind`, `damaged`, `wrong_item`.

## Rules

Written in EARS form: WHEN something is true, THE SYSTEM SHALL do something.

- **R1.** WHEN the item has no delivered date THE SYSTEM SHALL refuse the return with the message "not delivered yet".
- **R2.** WHEN the reason is `changed_mind` and today is within 30 days of the delivered date THE SYSTEM SHALL accept
  the return.
- **R3.** WHEN the reason is `damaged` or `wrong_item` and today is within 60 days of the delivered date THE SYSTEM
  SHALL accept the return.
- **R4.** WHEN today is after the return window THE SYSTEM SHALL refuse the return with the message "return window
  closed".
- **R5.** WHEN the item is final sale and the reason is `changed_mind` THE SYSTEM SHALL refuse the return with the
  message "final sale".
- **R6.** WHEN a return is accepted for `changed_mind` THE SYSTEM SHALL refund the item price less a 10% restocking
  fee.
- **R7.** WHEN a return is accepted for `damaged` or `wrong_item` THE SYSTEM SHALL refund the item price and the
  shipping the customer paid.
- **R8.** WHEN a return is refused THE SYSTEM SHALL refund nothing.

## Out of scope

Exchanges, store credit, partial returns of a multi-pack, and anything about how the refund is paid.

## Done when

Every rule above has a passing test that names it, and the examples below give these answers.

| Item | Delivered | Today | Reason | Answer |
|---|---|---|---|---|
| Linen throw, $119.00, shipping $8.00 | 1 March | 20 March | changed_mind | accepted, refund $107.10 |
| Pour-over set, $64.50, shipping $6.00 | 1 March | 20 April | damaged | accepted, refund $70.50 |
| Oak ladle, $24.00, final sale | 1 March | 5 March | changed_mind | refused, "final sale" |
