# Tasks 001: Can this item be returned?

Do them in order. Each task ends with its tests passing. Tick a task only when that is true.

- [x] **T1. The types.** Create `src/returns_policy.py` with `Item` and `Decision` as in the plan, and a
  `decide_return` that raises `NotImplementedError`. Create `tests/test_returns_policy.py` with one test that builds
  an `Item`.
- [x] **T2. Bad input (R0).** Unknown reason, negative price, negative shipping share, and today before the
  delivered date each raise `ValueError`. One test for each.
- [x] **T3. The refusals, in order (R1, R5, R4, R8).** Tests for each refusal message, for a zero refund on each,
  and for the two cases where more than one refusal could apply (not delivered and final sale; final sale and past
  the window).
- [x] **T4. The windows (R2, R3, R9).** Tests for day 30 and day 31 with `changed_mind`, day 60 and day 61 with
  `damaged` and with `wrong_item`, and a final-sale item returned as `damaged`.
- [x] **T5. The refunds (R6, R7).** Tests for the fee on a price that divides evenly, on a price that ends in a half
  cent, and for the shipping share being refunded only for `damaged` and `wrong_item`.
- [x] **T6. The examples.** One test for each row of the table at the end of the spec.
- [x] **T7. Check against the principles.** Read `constitution.md` again and confirm each of the six holds. Run the
  whole suite one last time.
